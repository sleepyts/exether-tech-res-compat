"""Resolve production lists replaced by Exether after Tech & Res injects into them."""

import re
from collections import defaultdict
from pathlib import Path


def declarations(root, folder):
    # Preserve nested triggers, including quoted braces. Ignore commented-out recipes.
    header = re.compile(r'(?m)^(?:(REPLACE|INJECT):)?(building_[\w.-]+|pmg_[\w.-]+)\s*=\s*\{')
    tokens = re.compile(r'"[^"\n]*"|[{}]')
    for path in sorted((root / "common" / folder).glob("*.txt")):
        text = re.sub(r'("[^"\n]*")|#[^\n]*', lambda m: m[1] or "", path.read_text(encoding="utf-8-sig"))
        for match in header.finditer(text):
            depth = 1
            for token in tokens.finditer(text, match.end()):
                depth += (token[0] == "{") - (token[0] == "}")
                if not depth:
                    yield match[1], match[2], text[match.end():token.start()]
                    break
            else:
                raise ValueError(f"Unclosed {match[2]} in {path}")


def merge_lists(roe, tr, folder, field, valid):
    bases = {}
    targets = set()
    additions = defaultdict(list)
    pattern = re.compile(r'\b' + field + r'\s*=\s*\{([^{}]*)\}')
    for root in (roe, tr):
        for mode, key, body in declarations(root, folder):
            if not mode:
                if root == tr and key == "building_aircraft_industry":
                    if body.count("pmg_aeroplanes") != 1:
                        raise ValueError("Review the aircraft production chain")
                    bases[key] = body.replace("pmg_aeroplanes", "pmg_exether_aircraft")
                    targets.add(key)
                continue
            if mode == "REPLACE":
                if root == roe:
                    bases[key] = body
                elif key in bases:
                    # T&R moves dyes to chemicals and supplies a disabled default.
                    # Leave full building replacements (e.g. cosmetics) to T&R.
                    if key == "pmg_synthetic_dyes":
                        if not set(pattern.search(bases[key])[1].split()) <= set(pattern.search(body)[1].split()):
                            raise ValueError("Review Exether dye production")
                        bases[key] = body
                    else:
                        del bases[key]
                continue
            for group in pattern.findall(body):
                if root == tr:
                    targets.add(key)
                additions[key].extend(group.split())

    targets.intersection_update(bases)
    # The dedicated power patch handles grid transitions. Exether disables whaling.
    targets -= {"pmg_base_building_power_plant", "building_whaling_station"}
    if "pmg_synthetic_dyes" in bases:
        targets.add("pmg_synthetic_dyes")
    required = "building_oil_rig" if folder == "buildings" else "pmg_base_building_oil_rig"
    if required not in targets:
        raise ValueError(f"Review upstream drilling definitions for {required}")

    result = []
    # Exether moves the vanilla aircraft group to its airship yards. Its
    # cloudpiercers require airships, whereas T&R's recipes require civil planes.
    if folder == "production_method_groups":
        if "pmg_aeroplanes" not in targets:
            raise ValueError("Review aircraft production groups")
        aircraft = ["pm_no_aeroplane_production", "pm_aeroplane_production"] + additions.pop("pmg_aeroplanes")
        if len(set(aircraft)) != len(aircraft) or set(aircraft) - valid:
            raise ValueError("Invalid aircraft recipes")
        result.append('pmg_exether_aircraft = {\n\ttexture = "gfx/interface/icons/generic_icons/mixed_icon_base.dds"'
                      '\n\tproduction_methods = {\n\t\t' + '\n\t\t'.join(aircraft) + '\n\t}\n}')
    elif "building_aircraft_industry" not in targets:
        raise ValueError("Missing Tech & Res aircraft factory")
    for key in sorted(targets):
        body = bases[key]
        matches = list(pattern.finditer(body))
        if len(matches) != 1 or "@" in body:
            raise ValueError(f"Review production list for {key}")
        match = matches[0]
        names = list(dict.fromkeys(match[1].split() + additions[key]))
        if not names or set(names) - valid:
            raise ValueError(f"Missing entries for {key}: {set(names) - valid}")
        if key == "building_oil_rig" and not {
            "pmg_base_building_oil_rig", "pmg_transportation_building_oil_rig",
            "pmg_carbon_capture_building_oil_rig", "pmg_data_optimization_light_industry",
        }.issubset(names):
            raise ValueError("Missing godsblood production group")
        if key == "pmg_base_building_oil_rig" and not {
            "pm_steam_derricks", "pm_combustion_derricks",
            "pm_oil_horizontal_perforation", "pm_oil_hydraulic_fracturing",
        }.issubset(names):
            raise ValueError("Missing godsblood extraction method")
        # Only splice the ordered list. Keep Exether's building restrictions, AI,
        # and PM selection settings. Do not import unrelated construction laws.
        body = body[:match.start(1)] + "".join("\n\t\t" + name for name in names) + "\n\t" + body[match.end(1):]
        cleaned = "\n".join(line.rstrip() for line in body.splitlines() if line.strip())
        result.append(f"REPLACE:{key} = {{\n{cleaned}\n}}")
    print(f"Merged {len(result)} {folder}")
    return "\n\n".join(result) + "\n"


def production_links(roe, tr, groups, methods):
    for folder, field, valid in (("buildings", "production_method_groups", groups | {"pmg_exether_aircraft"}),
                                 ("production_method_groups", "production_methods", methods)):
        path = Path("common") / folder / "zzzzzzz_exether_production_links.txt"
        yield path, merge_lists(roe, tr, folder, field, valid)

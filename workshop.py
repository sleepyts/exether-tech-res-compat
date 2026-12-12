"""Assemble a standalone Workshop core from the compatibility builder's results."""

import argparse
import json
import re
import shutil
import tempfile
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from resource_goods import ECONOMIC_FILES, convert_crude
from steam_paths import steam_libraries


def write(root, path, content):
    target = root / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8-sig")


def write_resources(root, built):
    # The names of these effects are the public hooks used by Tech & Res.
    path = "common/scripted_effects/ztr_resource_creation_scripts.txt"
    text = (built / path).read_text(encoding="utf-8-sig")
    blocks = dict(re.findall(r"(?ms)^(\w+) = \{(.*?)^\}", text.replace("= { }", "= {\n}")))
    initializer = "create_tech_and_res_resource_deposits"
    at_start = re.findall(r"(?m)^\s*(\w+)\s*= yes\s*$", blocks.pop(initializer))
    effects = []
    states_by_building = {}
    if blocks.pop("ztr_great_terroir_add").strip():
        raise ValueError("Review new terrain effects before packaging")
    for effect, body in blocks.items():
        states = re.findall(r"this\s*=\s*s:(STATE_\w+)", body)
        deposit = re.search(r"change_resource_potential\s*=\s*\{\s*type = (\w+)\s+amount = (\d+)\s*\}", body)
        if not states or not deposit:
            raise ValueError(f"Review resource effect {effect}")
        building, amount = deposit.groups()
        seen = states_by_building.setdefault(building, set())
        if seen.intersection(states) or len(states) != len(set(states)):
            raise ValueError(f"Duplicate {building} allocation in {effect}")
        seen.update(states)
        traits = re.findall(r"add_state_trait\s*=\s*(\w+)", body)
        # Direct scopes avoid a full map scan each time a resource tier unlocks.
        effects.append(f"{effect} = {{")
        for state in sorted(states):
            effects.append(f"    s:{state} = {{")
            effects.extend(f"        add_state_trait = {trait}" for trait in traits)
            effects.append(f"        change_resource_potential = {{ type = {building} amount = {amount} }}")
            effects.append("    }")
        effects.append("}")
    if not set(at_start) <= blocks.keys() or len(at_start) != len(set(at_start)) or len(at_start) != 15:
        raise ValueError("Initial deposit hooks changed")
    effects.extend(["ztr_great_terroir_add = { }", initializer + " = {"])
    effects.extend(f"    {name} = yes" for name in at_start)
    effects.append("}")
    write(root, path, "\n".join(effects) + "\n")
    print("Deposit regions:", {k: len(v) for k, v in states_by_building.items()})


def write_automation(root):
    methods, groups = [], []
    labels = {"english": [], "simp_chinese": []}
    for building in ("gizmo_workshop", "potion_distillery", "thaumacore_foundry"):
        group = []
        for advanced in (False, True):
            prefix = "advanced" if advanced else "basic"
            tech = "embedded_control_systems" if advanced else "proto_digital_devices"
            icon = "pm_microprocessors" if advanced else "pm_electroniccomponents"
            goods = {"robotics": 3, "processors": 2} if advanced else {"tools": 5, "electroniccomponents": 3}
            for bonded in (False, True):
                base = f"pm_{prefix}_electric_control_building_{building}"
                key = base + ("_guild_bonded" if bonded else "")
                group.append(key)
                labor = "guild_bonded" if bonded else "laborers"
                methods.extend([f"{key} = {{", f"    unlocking_technologies = {{ {tech} }}",
                                f'    texture = "gfx/interface/icons/production_method_icons/{icon}.dds"',
                                "    required_input_goods = electricity"])
                if bonded:
                    methods.extend(["    unlocking_laws = { law_guild_bondage }", "    is_hidden_when_unavailable = yes"])
                else:
                    methods.append(f"    replacement_if_valid = {base}_guild_bonded")
                if not advanced:
                    methods.append("    state_modifiers = { workforce_scaled = { state_pollution_generation_add = 5 } }")
                methods.extend(["    building_modifiers = {", "        level_scaled = {",
                                f"            building_employment_{labor}_add = -1000",
                                f"            building_employment_machinists_add = {-500 if advanced else -100}",
                                "        }", "        workforce_scaled = {", "            goods_input_electricity_add = 2"])
                methods.extend(f"            goods_input_{good}_add = {value}" for good, value in goods.items())
                methods.extend(["        }", "    }", "}"])
                en = ("Advanced" if advanced else "Basic") + " Electric Control" + (" (Guild Bondage)" if bonded else "")
                cn = ("先进" if advanced else "基础") + "电气控制" + ("（行会契约劳工）" if bonded else "")
                for language, label in (("english", en), ("simp_chinese", cn)):
                    labels[language].append(f' {key}: "{label}"')
        groups.append(f"INJECT:pmg_automation_building_{building} = {{\n    production_methods = {{\n        " +
                      "\n        ".join(group) + "\n    }\n}")
    write(root, "common/production_methods/zz_exether_electric.txt", "\n".join(methods) + "\n")
    write(root, "common/production_method_groups/zz_exether_electric_groups.txt", "\n".join(groups) + "\n")
    for lang, lines in labels.items():
        write(root, f"localization/{lang}/exether_electric_l_{lang}.yml", "\n".join([f"l_{lang}:", *lines]) + "\n")


def write_economic_overrides(root, libraries):
    game = next(p / "common/Victoria 3/game" for p in libraries if (p / "common/Victoria 3/game").is_dir())
    providers = [game]
    for item in ("3385002128", "3279217222", "3472248460"):
        rel = Path("workshop/content/529340") / item
        providers.append(next(p / rel for p in libraries if (p / rel).is_dir()))
    providers.append(root)
    selected = {Path(name) for _, name in ECONOMIC_FILES}
    # Replay only affected objects with their original INJECT sequence. This
    # retains signed military fuel substitutions without injecting them twice.
    declaration = re.compile(r"(?m)^[ \t]*(?:([A-Z_]+):)?([\w.-]+)\s*=\s*\{")
    tokens = re.compile(r'"[^"\n]*"|[{}]')
    for folder in sorted({path.parent for path in selected}):
        files = {}
        for provider in providers:
            base = provider / "common" / folder
            meta = provider / ".metadata/metadata.json"
            if meta.is_file():
                replace = json.loads(meta.read_text(encoding="utf-8-sig")).get("game_custom_data", {}).get("replace_paths", [])
                if ("common/" + folder.as_posix()) in replace:
                    files.clear()
            files.update((p.relative_to(base), p) for p in base.rglob("*.txt"))
        chains = {}
        for filename, path in sorted(files.items(), key=lambda item: item[0].as_posix()):
            text = re.sub(r'("[^"\n]*")|#[^\n]*', lambda m: m[1] or "", path.read_text(encoding="utf-8-sig"))
            end = 0
            for m in declaration.finditer(text):
                if m.start() < end:
                    continue
                depth = 1
                for token in tokens.finditer(text, m.end()):
                    depth += (token[0] == "{") - (token[0] == "}")
                    if not depth:
                        break
                if depth:
                    raise ValueError(f"Unclosed object in {path}: {m[2]}")
                end = token.end()
                body = text[m.end()-1:end]
                mode, key = m[1] or "", m[2]
                if mode.startswith("TRY_") and key not in chains:
                    continue
                fixed = convert_crude(body) if folder / filename in selected else body
                if "INJECT" not in mode:
                    chains[key] = []
                chains.setdefault(key, []).append((mode, fixed, fixed != body))
        stages = {}
        for key, chain in sorted(chains.items()):
            if not any(changed for _, _, changed in chain):
                continue
            if "INJECT" in chain[0][0]:
                raise ValueError(f"Missing base declaration for {key}")
            for index, (mode, body, _) in enumerate(chain):
                if "@" in body:
                    raise ValueError(f"Review file-scoped constants in {key}")
                body = "\n".join(line.rstrip() for line in body.splitlines() if line.strip())
                stages.setdefault(index, []).append(f"{mode if index else 'REPLACE'}:{key} = {body}")
        for index, objects in stages.items():
            write(root, Path("common") / folder / f"zzzzzz_exether_resource_{index:02}.txt", "\n\n".join(objects) + "\n")


def package(built, output, libraries):
    if output.exists():
        raise FileExistsError(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as temporary:
        root = Path(temporary) / "Exether_TechRes_Workshop"
        shutil.copytree(Path(__file__).resolve().parent / "mod", root)
        shutil.copytree(Path(__file__).resolve().parent / "workshop", root, dirs_exist_ok=True)
        meta_path = root / ".metadata/metadata.json"
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        meta.update(name="Exether × Tech & Res | Workshop Core", id="exether.techres.workshop.core",
                    short_description="Exether deposits, industry, calendar and vampire decisions for Tech & Res.")
        deps = [("com.github.Victoria-3-Modding-Co-op.Community-Mod-Framework", "Community Mod Framework"),
                ("com.gitlab.kevin.solovjov.realms-of-exether", "Realms of Exether"), ("tech.res", "Tech & Res")]
        meta["relationships"] = [dict(rel_type="dependency", id=key, display_name=name, resource_type="mod", version="*")
                                 for key, name in deps]
        meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        write_resources(root, built)
        write_automation(root)
        # This file is generated by our builder from pairs of building/group IDs.
        path = "common/buildings/zzzz_exether_industry.txt"
        links = (built / path).read_text(encoding="utf-8-sig")
        if not re.fullmatch(r"(?:\s*INJECT:building_\w+\s*=\s*\{\s*production_method_groups\s*=\s*\{(?:\s+pmg_\w+)+\s*\}\s*\}\s*)+", links):
            raise ValueError("Review building injections before packaging")
        write(root, path, links)
        write_economic_overrides(root, libraries)
        for folder in ("buildings", "production_method_groups"):
            path = Path("common") / folder / "zzzzzzz_exether_production_links.txt"
            write(root, path, (built / path).read_text(encoding="utf-8-sig"))
        write(root, "common/history/global/ztr_global.txt",
              "GLOBAL = {\n    create_tech_and_res_resource_deposits = yes\n    every_country = {\n"
              "        ztr_development_initialize = yes\n        trigger_event = ztr_economic_update.1\n    }\n}\n")
        # Mask only files the full builder explicitly marked as Earth-only.
        for source in (built / "common").rglob("*.txt"):
            if source.read_text(encoding="utf-8-sig").strip() == "# Earth-specific content omitted on the Exether map.":
                write(root, source.relative_to(built), "# Unused on the Exether map.\n")
        archive = Path(temporary) / "package.zip"
        with ZipFile(archive, "w", ZIP_DEFLATED) as zipfile:
            for path in sorted(root.rglob("*")):
                if path.is_file():
                    zipfile.write(path, path.relative_to(root.parent))
        # Copy to a sibling so the distributed zip inherits the destination ACL.
        sibling = output.with_name(output.name + ".partial")
        with sibling.open("xb") as target:
            try:
                with archive.open("rb") as source:
                    shutil.copyfileobj(source, target)
            except BaseException:
                target.close()
                sibling.unlink()
                raise
        sibling.rename(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("built", type=Path, help="Full local build produced by build.py")
    parser.add_argument("output", type=Path, help="New zip path")
    parser.add_argument("--steamapps", type=Path, action="append", default=[], help="Additional Steam library")
    args = parser.parse_args()
    package(args.built, args.output, args.steamapps + steam_libraries())

"""Map resource references in the full build and its Workshop overlay."""

import re

ECONOMIC_FILES = [
    ('tr', 'buildings/ztr_energy_buildings.txt'),
    ('tr', 'buildings/ztr_vanilla_modified_buildings.txt'),
    ('tr', 'technology/technologies/ztr_new_production.txt'),
    ('tr', 'technology/technologies/ztr_modified_mr_production.txt'),
    ('tr', 'treaty_articles/ztr_goods_transfer.txt'),
    ('tr', 'scripted_triggers/ztr_vanilla_triggers.txt'),
    ('tr', 'pop_needs/ztr_pop_needs.txt'),
    ('tr', 'prestige_goods/ztr_prestige_goods.txt'),
    ('roe', 'ship_modifications/00_ship_modifications.txt'),
    ('game', 'ship_modifications/01_utility_modifications.txt'),
    ('tr', 'ship_modifications/ztr_vanilla_ship_modifications.txt'),
    ('game', 'ship_types/00_ship_types.txt'),
    ('tr', 'ship_types/ztr_navy_ship_types.txt'),
    ('game', 'combat_unit_types/00_land_combat_unit_types.txt'),
    ('tr', 'combat_unit_types/ztr_infantry_combat_unit_types.txt'),
    ('tr', 'combat_unit_types/ztr_tank_combat_unit_types.txt'),
    ('game', 'mobilization_options/00_mobilization_option.txt'),
    ('tr', 'mobilization_options/ztr_vanilla_mobilization_option.txt'),
]
crude_operand = re.compile(
    r'("[^"\n]*"|\#[^\n]*)|(?<=goods_input_)oil(?=_(?:add|mult)\b)'
    r'|(?<=g:)oil\b|(?P<assignment>\b(?:base_good|goods)\s*=\s*)oil\b'
)

def convert_crude(text):
    return crude_operand.sub(
        lambda m: m[1] if m[1] is not None else (m['assignment'] or '') + 'godsblood',
        text,
    )

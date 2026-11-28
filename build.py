from pathlib import Path
import re,json,hashlib,random,collections
import argparse
import shutil
from tempfile import TemporaryDirectory

parser = argparse.ArgumentParser(description="Build the Exether + Tech & Res compatibility mod from local Steam subscriptions.")
parser.add_argument("--steamapps", required=True, type=Path, help="Steam library's steamapps directory")
parser.add_argument("--workshop", type=Path, help="Override the workshop/content/529340 directory")
parser.add_argument("--ui-fonts", action="store_true", help="Build the optional Chinese UI font configuration using UNIPOLAR and the RoE Chinese translation")
parser.add_argument("--output", type=Path, default=Path("dist/Exether_TechRes_115"), help="New directory for the finished mod")
args = parser.parse_args()
w = args.workshop or args.steamapps / "workshop/content/529340"
roe,tr,old=[w/i for i in ('3279217222','3472248460','3594039791')]
game = args.steamapps / "common/Victoria 3/game"
for required in (game, roe, tr, old, w/"3385002128"):
    if not required.is_dir():
        parser.error(f"Missing input directory: {required}")
if args.output.exists():
    parser.error(f"Output already exists: {args.output}. Choose a new directory.")
args.output.parent.mkdir(parents=True, exist_ok=True)
staging = TemporaryDirectory(dir=args.output.parent)
out = Path(staging.name) / "Exether_TechRes_115"
def read(p): return p.read_text(encoding='utf-8-sig')
def put(rel,s):
    p=out/rel
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(s,encoding='utf-8-sig' if p.suffix=='.txt' else 'utf-8')
def blocks(s):
    return re.finditer(r'(?ms)^([\w:]+)\s*=\s*\{(.*?)^\}',s)
def rng(s): return random.Random(int.from_bytes(hashlib.sha256(s.encode()).digest()[:8],'big'))
def inert(rel):put(rel,'# Earth-specific content omitted on the Exether map.\n')
put('.metadata/metadata.json',json.dumps(dict(name='Exether + Tech & Res | 1.15 Compatibility',id='local.exether.techres.115',version='1.0.0',supported_game_version='1.15.*',short_description='Exether resource deposits, industry, technology and UI compatibility.',tags=['Gameplay'],relationships=[],game_custom_data=dict(multiplayer_synchronized=True)),indent=2))
put('common/defines/zz_exether_hiring.txt', '''NEconomy = {
    MIN_POPS_PER_PROFESSION = 999
}
''')
states={}
areas=collections.defaultdict(list)
for f in sorted((roe/'map_data/state_regions').glob('*.txt')):
    if 'seas' in f.stem:continue
    for b in blocks(read(f)):
        if 'subsistence_building' not in b[2]:continue
        states[b[1]]=b[2]
        areas[f.stem].append(b[1])
assert len(states)>600
rel='common/scripted_effects/ztr_resource_creation_scripts.txt'
source=read(tr/rel)
counts=collections.Counter()
mapping={}
dry_patterns='desert|dune|wasteland|badland'
for key,feature in {'water':'river|lake|rain|wetland|jungle','copper':'iron_mine|cloudsilver_mine','commonores':'iron_mine|coal_mine','advancedores':'wishstone_mine|mountain','rare_earths':'lapis_mine|wishstone_mine','good_uranium':'mountain|sulfur_mine','bauxite':'jungle|plateau','gas':'oil_rig|coal_mine'}.items():
    groups=[b for b in blocks(source) if (b[1].startswith(key+'_') or key=='water' and '_water_deposits' in b[1]) and 'change_resource_potential' in b[2]]
    assert groups,key
    weights=[len(set(re.findall(r'this\s*=\s*s:(STATE_\w+)',g[2]))) for g in groups]
    # One water potential per land region. Other resources retain the source map's relative rarity.
    total=sum(weights)
    for area,candidates in areas.items():
        rand=rng(key+area)
        score={s:rand.random()+(0.23 if re.search(feature,states[s]) else 0)-(0.38 if key=='water' and re.search(dry_patterns,states[s]) else 0) for s in candidates}
        ranked=sorted(candidates,key=score.get,reverse=True)
        n=len(ranked) if key=='water' else min(len(ranked),max(1,round(total*len(ranked)/650)))
        end=0
        for g,weight in reversed(list(zip(groups,weights))):
            start=end
            end+=weight
            selected=ranked[round(start*n/total):round(end*n/total)]
            mapping.setdefault(g[1],[]).extend(selected)
            counts[key]+=len(selected)
    assert len(set(s for g in groups for s in mapping[g[1]]))==counts[key]
def deposits(m):
    name,body=m[1],m[2]
    if name=='create_tech_and_res_resource_deposits':
        return re.sub(r'^\s*(ztr_great_terroir_add|dubois_add_volcanoes) = yes','',m[0],flags=re.M)
    if name not in mapping:return name+' = { }'
    region_list='\n'.join('                this = s:'+s for s in mapping[name])
    if not region_list:return name+' = { }'
    result,n=re.subn(r'OR\s*=\s*\{[^{}]*\}',lambda _: 'OR = {\n'+region_list+'\n            }',m[0],count=1)
    assert n and 'change_resource_potential' in result
    return result
put(rel,re.sub(r'(?ms)^([\w:]+)\s*=\s*\{(.*?)^\}',deposits,source))
assert not (set(re.findall(r'this\s*=\s*s:(STATE_\w+)',read(out/rel)))-states.keys())
put('common/history/global/ztr_global.txt','''GLOBAL = {
    create_tech_and_res_resource_deposits = yes
    every_country = {
        ztr_development_initialize = yes
        trigger_event = ztr_economic_update.1
    }
}
''')
for rel in ['common/history/global/ztr_starting_technologies_historical.txt','common/decisions/ztr_decolonization_decisions.txt','common/decisions/ztr_flavor_decisions.txt']:
    inert(rel)
for folder in ('common/history/buildings','common/country_definitions','common/geographic_regions'):
    for f in (tr/folder).glob('*.txt'):
        if not (roe/f.relative_to(tr)).exists():inert(f.relative_to(tr))
# Stop Earth-specific news, wars and decolonization at their dispatch points.
rel='common/on_actions/ztr_on_actions.txt'
s=read(tr/rel)
earth=re.compile(r'^(brazil_pop|france_pop|germany_pop|usa_economy|japan_economy|irish_independence|super_germany|flavor_middle_east|swiss_neutrality|ztr_chinese_civil_war|ztr_two_chinas|ztr_decolonization_age)_on_')
for b in list(blocks(s)):
    if earth.match(b[1]):s=s.replace(b[0],'')
s='\n'.join(line for line in s.splitlines() if not earth.match(line.strip()))
put(rel,s.replace('year > 1950','year > 1292'))
rel='common/game_rules/ztr_game_rules.txt'
put(rel,read(tr/rel).replace('default = allow_ztr_decolonization_content','default = no_ztr_decolonization_content'))
put('common/defines/zz_exether_calendar.txt','NGame = {\n    START_DATE = "1178.1.1"\n    END_DATE = "1378.1.1"\n}\n')
def defs(folder,prefix):
    keys=set()
    for root in (game,roe,tr):
        for f in (root/'common'/folder).glob('*.txt'):
            keys.update(re.findall(r'(?m)^(?:\w+:)?('+prefix+r'\w+)\s*=\s*\{',read(f)))
    return keys
buildings=defs('buildings','building_')
pmgs=defs('production_method_groups','pmg_')
injections=collections.defaultdict(set)
for filename in ('ztr_roe_new_resources_buildings','ztr_03_roe_mines_data','ztr_01_roe_industry_add_data_auto'):
    for b in blocks(read(old/f'common/buildings/{filename}.txt')):
        target=b[1].split(':')[-1]
        if target in buildings:injections[target].update(set(re.findall(r'pmg_\w+',b[2]))&pmgs)
# Preserve RoE production groups when T&R redefines the whole building.
for b in blocks(read(tr/'common/buildings/ztr_vanilla_modified_buildings.txt')):
    if not b[1].startswith('REPLACE:'):continue
    target=b[1].split(':')[1]
    for f in (roe/'common/buildings').glob('*.txt'):
        for ro in blocks(read(f)):
            if ro[1].split(':')[-1]==target:
                extra=set(re.findall(r'pmg_\w+',ro[2]))-set(re.findall(r'pmg_\w+',b[2]))
                injections[target].update(g for g in extra if g in pmgs and any(k in g for k in ('magic','artifi','potion','thaum','golem')))
put('common/buildings/zzzz_exether_industry.txt',''.join('INJECT:'+k+' = {\n    production_method_groups = {\n'+''.join('        '+g+'\n' for g in sorted(gs))+'    }\n}\n' for k,gs in sorted(injections.items()) if gs))
print('Land states',len(states),'resources',dict(counts),'industry links',sum(map(len,injections.values())))
# Reuse the installed UI type families with their actual assets. Preserve Exether map labels.
if args.ui_fonts:
    font_root = w / "3725477773"
    families = json.loads(Path(__file__).with_name("ui-fonts.json").read_text(encoding="utf-8"))
    def apply_ui_fonts(match):
        block = match[0]
        name = re.search(r'name\s*=\s*"([^"]+)"', block)[1]
        if name not in families:
            return block
        files = "".join(f'            "{path}"\n' for path in families.pop(name))
        pattern = r'(languages\s*=\s*\{\s*"l_simp_chinese"\s*\}\s*files\s*=\s*\{)[^}]+\}'
        result, count = re.subn(pattern, lambda m: m[1] + "\n" + files + "        }", block)
        if count == 0 and name.startswith("glu_"):
            return block[:-1] + '    group = {\n        languages = { "l_simp_chinese" }\n        files = {\n' + files + '        }\n    }\n}'
        if count != 1:
            raise ValueError(f"Unexpected Chinese font group in {name}")
        return result
    font = re.sub(r'(?ms)^fontfiles\s*=\s*\{.*?^\}', apply_ui_fonts, read(font_root / "fonts/fonts.font"))
    if families:
        raise ValueError(f"Missing font families: {list(families)}")
    put("fonts/fonts.font", font)
    for path in set(re.findall(r'"(fonts/smd_fonts/[^"]+)"',font)):
        (out/path).parent.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(font_root/path,out/path)
    exfont=read(w/'3284862608/fonts/1fonts.font')
    put('fonts/1fonts.font',re.sub(r'(?ms)^font = \{\s*name = "Fancy".*?^\}', '',exfont))

translations=w/'2880069248/localization/replace/simp_chinese/Tech & Res'
for f in translations.glob('*.yml'):
    dest=out/'localization/simp_chinese/replace'/f.name
    dest.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(f,dest)

widgets={'character_panel.gui':['heir_and_favorite_character_portraits'],
         'market_panel.gui':['goods_prestige_goods_breakdown_list_item_selected'],
         'goods_panel.gui':['goods_prestige_goods_distribution'],
         'journal_entry.gui':['historical_journal_entry_outcome_icon_button','scripted_journal_entry_goal'],
         'shared/progressbars.gui':['scripted_progressbar_dynamic']}
declarations=[]
for file,names in widgets.items():
    src=read(game/'gui'/file)
    for name in names:
        declaration=re.search(r'(?ms)^\ttype '+name+r'\s*=.*?^\t\}',src)[0]
        assert declaration.count('{')==declaration.count('}')
        declarations.append(declaration)
put('gui/zz_exether_shared_widgets.gui','types exether_compat_widgets {\n'+'\n'.join(declarations)+'\n}\n')
rel='gui/ingame_hud.gui'
put(rel,read(roe/rel).replace('naval_mission_map_list_panel = {}',''))

# The world conversion keeps quinine as an inaccessible placeholder.
rel='common/technology/technologies/ztr_mr_society.txt'
techbody=read(tr/rel)
micro=next(m for m in blocks(techbody) if m[1].endswith(':theiler_microbiology_tech'))
put(rel,techbody.replace(micro[0],micro[0].replace('quinine','colonization')))
rel='common/technology/technologies/ztr_new_production.txt'
put(rel,read(tr/rel).replace('building_group_bg_natural_gas_extraction_throughput_add','building_natural_gas_rig_throughput_add'))
for rel in ['common/scripted_effects/ztr_demography_scripts.txt','common/journal_entries/ztr_je_population.txt','common/journal_entries/ztr_vanilla_je.txt']:
    put(rel,re.sub(r'(\byear\s*[<>=]+\s*)(1[89]\d\d|20\d\d)',lambda m:m[1]+str(int(m[2])-658),read(tr/rel)))

electric={}
for file in ['ztr_roe_auto_production_methods','ztr_roe_auto_production_methods_guild_bonded']:
    for m in blocks(read(old/f'common/production_methods/{file}.txt')):
        body=m[0]
        if m[1].endswith('_guild_bonded'):
            body=body.replace('{','{\n    is_hidden_when_unavailable = yes\n    unlocking_laws = { law_guild_bondage }',1)
        electric[m[1]]=body
assert len(electric)==12
put('common/production_methods/zz_exether_electric.txt','\n\n'.join(electric.values()))
group_defs=[]
cn=['l_simp_chinese:']
en=['l_english:']
for target in ['gizmo_workshop','potion_distillery','thaumacore_foundry']:
    name='pmg_automation_building_'+target
    methods=[key for key in electric if '_building_'+target in key]
    assert len(methods)==4 and name in pmgs
    group_defs.append('INJECT:'+name+' = {\n    production_methods = {\n'+''.join('        '+key+'\n' for key in methods)+'    }\n}')
    for key in methods:
        advanced=key.startswith('pm_advanced_')
        bonded=key.endswith('_guild_bonded')
        cn.append(' '+key+': "'+('先进电气控制' if advanced else '基础电气控制')+('（行会契约劳工）' if bonded else '')+'"')
        en.append(' '+key+': "'+('Advanced' if advanced else 'Basic')+' Electric Control'+(' (Guild Bondage)' if bonded else '')+'"')
put('common/production_method_groups/zz_exether_electric_groups.txt','\n\n'.join(group_defs)+'\n')
for language,lines in [('english',en),('simp_chinese',cn)]:
    put(f'localization/{language}/exether_electric_l_{language}.yml','\ufeff'+'\n'.join(lines)+'\n')

# Preserve the geographic aliases supplied by RoE. The game's city renderer
# evaluates these tests repeatedly for each hub, including during map setup.
regions=set(re.findall(r'(?m)^(geographic_region_\w+)\s*=',read(roe/'common/geographic_regions/roe_geographic_regions.txt')))
for root,file in [(game,'00_gfx_buildings_graphics_triggers'),(tr,'ztr_city_graphics_triggers')]:
    rel=f'common/scripted_triggers/{file}.txt'
    contents=read(root/rel)
    for exp,valid in [(r'\bthis\s*=\s*s:(STATE_\w+)',states),
                      (r'\bis_in_geographic_region\s*=\s*(geographic_region_\w+)',regions)]:
        contents=re.sub(exp,lambda m:m[0] if m[1] in valid else 'always = no',contents)
    put(rel,contents)

# Framework overlays use Earth-only culture/religion comparisons on each
# weekly political movement update. Keep their generic mechanics intact.
allowed={'s':states}
for prefix,folder in [('cu','cultures'),('rel','religions')]:
    allowed[prefix]={name for f in (roe/'common'/folder).glob('*.txt')
                     for name in re.findall(r'(?m)^(\w+)\s*=\s*\{',read(f))}
    assert allowed[prefix]
cmf=w/'3385002128'
files=[(cmf,'common/laws/com_trade_policy.txt'),(tr,'common/political_movements/ztrpol_vanilla_ideological_movements.txt')]
files.extend((cmf,str(f.relative_to(cmf))) for f in (cmf/'common/political_movements').glob('ycom*.txt'))
for root,rel in files:
    src=read(root/rel)
    ids=r'(cu|rel|s):(\w+)'
    comparison=r'\b(?:country_has_primary_culture|country_has_state_religion|culture|is_homeland|(?:root\.country_definition\.)?religion|state_region|this)\s*=\s*'
    def valid_scope(m):
        return m[0] if m[2] in allowed[m[1]] else 'always = no'
    fixed=re.sub(comparison+ids,valid_scope,src)
    fixed=re.sub(r'\b'+ids+r'\s*=\s*this\b',valid_scope,fixed)
    if fixed!=src:put(rel,fixed)

# The Masquerade's successful outcome leaves its indefinite fast on the
# country after the journal buttons disappear, including in existing saves.
put('common/decisions/exether_end_vampire_fast.txt', '''exether_end_vampire_fast = {
    is_shown = {
        has_modifier = vampires_ascendant
        has_modifier = modifier_vampire_fast
    }
    possible = { always = yes }
    when_taken = {
        remove_modifier = modifier_vampire_fast
    }
    ai_chance = { value = 0 }
}
''')
for language,title,description in [
    ('simp_chinese','解除吸血鬼禁食期','避世潜藏已经结束。解除禁食令，恢复转化仪式。'),
    ('english','End the Vampire Fast','The Masquerade has ended. Lift the fast and resume the initiation rites.'),
]:
    put(f'localization/{language}/exether_end_vampire_fast_l_{language}.yml',
        f'\ufeffl_{language}:\n exether_end_vampire_fast: "{title}"\n exether_end_vampire_fast_desc: "{description}"\n')

out.rename(args.output)
staging.cleanup()
print(f"Built {args.output.resolve()}")

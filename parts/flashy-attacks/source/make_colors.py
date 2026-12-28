"""Swing colour by the weapon's element and by the combat enchantment. make_colors.py <attrs.pkl> <resources pack folder> <data pack folder>"""
import sys,json,pickle,pathlib,collections
A=pickle.load(open(sys.argv[1],'rb'))[0]; res,dat=map(pathlib.Path,sys.argv[2:4])
E=dict(fire=('FFC24A','FF5A00'),frost=('C8F4FF','35B4FF'),storm=('A8DCFF','2E7BFF'),blood=('FF5548','C00020'),soul=('B8FFF4','19B8A6'),shadow=('C58BFF','6A22D0'),arcane=('FFB8FF','C23BFF'),holy=('FFF6C8','FFC93C'),nature=('D8FF9A','4FB82A'),water=('BDF0FF','1E8FD6'),wind=('F4FFFB','A8E8D8'),earth=('FFDFA8','B87A33'))
W=dict(fire='incinerator infernal_forge brimstone emberblade emberlash flamewind hearthflame molten_edge soulpyre sunfire wickpiercer _fire fiery ruby duskrend',
 frost='frost frostfall great_frost icewhisper glacial rimescourge',storm='electric mjolnir stormbringer storms_edge stormscale thunderbrand lightning tempest ionbound astrape',
 blood='bloodwake ribboncleaver jawbreaker terrible maze_rose greed',soul='soulkeeper soulrender soulstealer soulstalker soul_great wraithfang wraithmaw lichblade gloampiercer',
 shadow='void_forge ender_dragon wither dreadwhisper shadow twilight athame withered devourer chorus duskfall tesseract enigma',arcane='arcane arcanethyst magiblade magic magiscythe magispear stars_edge caelestis unique_staff_damage',
 holy='holy paladins:acolyte righteous consecrated oathkeeper dawnwatch cathedral solar sunsovereign paladin_lance sentinel_lance dawnquiver heavens_fall bulwark staff_heal golden_halbert',
 nature='nature bramblethorn hiveheart mossy toxic waxweaver acidic',water='coral tidal ceraunus livyatan dreadtide tidepiercer aqua elder_guardian kelp anchor',wind='_wind whisperwind feather clouds aether',earth='terra clay stone_mace')
values={}; n=collections.Counter()
for k in sorted(A):
    if k.startswith('bettercombat:') or '_compat/' in k: continue
    best=max(((len(w),e) for e,ws in W.items() for w in ws.split() if any(('_'+k.replace(':','_:_')+'_').find('_'+w.replace(':','_:_').strip('_')+x)>=0 for x in ('_','s_'))),default=None)
    if best: e=best[1]; values[k]=dict(color_hex=E[e][0],color_hex_sec=E[e][1],light=True); n[e]+=1
ench=dict(chain_lightning='storm',frostbite='frost',battle_rhythm='holy',maelstrom='shadow',restless_souls='soul',lifesteal='blood')
d=res/'assets/oathfall_flashy/bc_particle'; d.mkdir(parents=True,exist_ok=True)
(res/'pack.mcmeta').write_text('{"pack":{"pack_format":15,"description":"Swing colours"}}')
(d/'weapon_settings.json').write_text(json.dumps(dict(replace=False,values=values),indent=1))
(d/'enchantment_settings.json').write_text(json.dumps(dict(replace=False,values={'oathfall_enchants:'+a:dict(color_hex=E[e][0],color_hex_sec=E[e][1],light=True) for a,e in ench.items()}),indent=1))
t=dat/'data/slashh/tags/items'; t.mkdir(parents=True,exist_ok=True)
(dat/'pack.mcmeta').write_text('{"pack":{"pack_format":15,"description":"Cut marks for every melee weapon"}}')
skip=('bow','wand')
(t/'slashes.json').write_text(json.dumps(dict(replace=False,values=[dict(id=k,required=False) for k in sorted(A) if not k.startswith('bettercombat:') and not any(s in k for s in skip) and 'attack' not in k and '_compat/' not in k]),indent=1))
t=res/'assets/oathfall_trails'; t.mkdir(parents=True,exist_ok=True)
(t/'colors.json').write_text(json.dumps(dict(weapons={k:[v['color_hex'],v['color_hex_sec']] for k,v in values.items()},enchantments={'oathfall_enchants:'+a:E[e] for a,e in ench.items()}|{'minecraft:fire_aspect':E['fire']}),indent=1))
print(dict(n),len(values))

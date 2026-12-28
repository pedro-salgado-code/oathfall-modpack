"""Writes the two lists of buried places: for missions (marked underground = true) and for danger titles (those plus EXTRA)."""
import tomllib,glob,json,pathlib
ids=[]
for f in sorted(glob.glob('/mnt/project-files/modpack/parts/quests/source/0*.toml')):
    for q in tomllib.load(open(f,'rb'))['quest']:
        if q.get('underground') and q.get('visit',True):
            p=q['place']; p=p if isinstance(p,list) else [p]; ids+=[i for i in p if i not in ids]
o=pathlib.Path(str(pathlib.Path(__file__).resolve().parent)+'/oathfall-visits/data/oathfall_visits/tags/worldgen/structure/underground.json'); o.parent.mkdir(parents=True,exist_ok=True)
o.write_text(json.dumps({"values":[{"id":i,"required":False} for i in ids]},indent=1)+"\n")
# Buried places no mission marks. Their danger title must not come up on the surface either.
EXTRA=[
 "minecraft:mineshaft",
 "minecraft:mineshaft_mesa",
 "minecraft:stronghold",
 "terralith:underground/witch_hut",
 "terralith:underground_cabin",
 "dwarfs_tyranny:abandoned_village",
 "aquamirae:pirate_shelter",
 "eeeabsmobs:coreforge_ruins",
 "dungeons_arise:mining_system",
 "kobolds:kobold_den_pirate",
 "threateningly_mobs:distortion_dungeon"
]
(o.parent/'buried.json').write_text(json.dumps({"values":[{"id":i,"required":False} for i in ids+[e for e in EXTRA if e not in ids]]},indent=1)+"\n")

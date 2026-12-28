# lists tree features and village houses for the tree test
import zipfile,glob,json,re,random,io
feat=[];house=[]; random.seed(3)
for j in sorted(glob.glob("/tmp/w/n6/srv/*.jar")):
    z=zipfile.ZipFile(j)
    for n in z.namelist():
        m=re.match(r"data/([^/]+)/worldgen/configured_feature/(.+)\.json$",n)
        if m:
            t=z.read(n).decode("utf8","replace")
            if '"trunk_provider"' in t or '"minecraft:tree"' in t: feat.append(m[1]+":"+m[2])
        m=re.match(r"data/([^/]+)/structures/(.*(?:village|house|town).*)\.nbt$",n)
        if m and re.search(r"house|home|small|medium|inn|farm",m[2]): house.append(m[1]+":"+m[2])
van=["oak","birch","spruce","jungle_tree","mega_jungle_tree","mega_spruce","mega_pine","dark_oak","acacia","cherry","mangrove","tall_mangrove","fancy_oak","swamp_oak","azalea_tree","crimson_fungus","warped_fungus","huge_red_mushroom"]
feat=["minecraft:"+x for x in van]+sorted(set(feat)-{"minecraft:"+x for x in van})
vh=[f"minecraft:village/{b}/houses/{b}_small_house_{i}" for b in("plains","taiga","savanna","snowy") for i in(1,2,3)]
import collections; print(len(feat),len(house),collections.Counter(f.split(":")[0] for f in feat),collections.Counter(h.split(":")[0] for h in house))
house=vh+random.sample(house,min(70,len(house)))
open("/tmp/w/trees/trees_test.js","w").write("const FEAT="+json.dumps(feat)+";\nconst HOUSE="+json.dumps(house)+";\n"+open("/tmp/w/trees/body.js").read())

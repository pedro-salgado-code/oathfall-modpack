"""Fights bosses one after another on a running test server. usage: run.py a|b <out.jsonl> <plan.json>
plan: [{"boss":id,"act":n,"kit":"plain|ench","players":1|2,"mode":"trade|dodge"}]"""
import sys,json,time,pathlib,re; sys.path.insert(0,'/tmp/verify')
import game
sv,out,plan=sys.argv[1:]; plan=json.loads(plan if plan[0]=='[' else open(plan).read())
D=pathlib.Path('/tmp/verify-run')/sv; r=game.Rcon(dict(a=25601,b=25701)[sv]); do=lambda c:r.send(2,c).strip()
P='head chest legs feet'.split()
SETS={ # armor and weapon a melee player has when meeting that act's bosses
 'heavy':{1:('paladins:paladin_armor','paladins:iron_claymore'),2:('rogues:berserker_armor','paladins:diamond_claymore'),4:('rogues:netherite_berserker_armor','paladins:netherite_claymore'),6:('armory_rpgs:destroyer_armor','arsenal:unique_claymore_1')},
 'light':{1:('wizards:wizard_robe','paladins:iron_claymore'),2:('wizards:fire_robe','paladins:diamond_claymore'),4:('wizards:netherite_fire_robe','paladins:netherite_claymore'),6:('armory_rpgs:scarlet_robe','arsenal:unique_claymore_1')}}
LVL={1:(2,2),2:(3,3),3:(4,4),4:(4,5),5:(4,5),6:(4,5)} # protection, sharpness
def gear(act,kit,cls):
    s,w=SETS[cls][max(a for a in SETS[cls] if a<=act)]; g={}
    for slot,i in [(p,f'{s}_{p}') for p in P]+[('mainhand',w)]:
        if kit=='ench':
            n,l=('sharpness',LVL[act][1]) if slot=='mainhand' else ('protection',LVL[act][0])
            i=do(f'scaled {act} {i}{{Enchantments:[{{id:"minecraft:{n}",lvl:{l}s}}]}}')
        g[slot]=i
    return g
# these wait for a talk, an item or a visitor before they fight
WAKE={'eeeabsmobs:immortal':'{isActive:1b}','aether:valkyrie_queen':'{Ready:1b}','netherman:azazel_human':'{BossState:5}','cataclysm:ancient_remnant':'{has_necklace:1b,Power:1b}'}
def fight(p):
    do('sprint 0')
    for n in('ann','ben'): do('ft stop '+n)
    do('wipe'); do('sprint 60'); time.sleep(.25); do('sprint 0'); do('wipe')
    do('sprint 0'); do('difficulty normal'); do('time set noon'); do('weather clear 100000')
    do('fill -44 199 -44 44 199 44 minecraft:grass_block'); do('fill -44 195 -44 44 198 44 minecraft:stone')
    for y in(200,203,206): do(f'fill -44 {y} -44 44 {y+2} 44 minecraft:air')
    names=('ann','ben')[:p.get('players',1)]; act=p['act']
    said=[]
    for k,n in enumerate(names):
        job=dict(pos=[13,200,-3+6*k],gear=gear(act,p['kit'],p.get('cls','heavy')),target={'tag':'boss'},mode=p['mode'],potions=p.get('potions',0),food=0,wait=1,giveUp=p.get('giveUp',1500),maxTicks=p.get('max',7000))
        (D/f'fight-{n}.json').write_text(json.dumps(job)); (D/f'fight-test/{n}.json').unlink(missing_ok=True)
        said.append(do(f'ft start {n} fight-{n}.json'))
    s=do(f'summon {p["boss"]} 0 200 0'); do(f'tag @e[type={p["boss"]}] add boss')
    if p['boss'] in WAKE: do(f'data merge entity @e[tag=boss,limit=1] '+WAKE[p['boss']])
    hp=do(f'attribute @e[tag=boss,limit=1] minecraft:generic.max_health get'); at=do(f'attribute @e[tag=boss,limit=1] minecraft:generic.attack_damage get')
    do('sprint 14000'); t=time.time()
    while time.time()-t<p.get('wall',90):
        st=do('ft status')
        if 'running' not in st: break
        time.sleep(.4)
    boss=do('data get entity @e[tag=boss,limit=1] Health'); left=re.search(r': ([\d.]+)f',boss)
    for n in names: do('ft stop '+n)
    do('sprint 0')
    num=lambda x:(m:=re.search(r'is ([\d.]+)',x)) and float(m[1])
    res=dict(p,hp=num(hp),attack=num(at),left=float(left[1]) if left else 0,wall=round(time.time()-t,1),start=said[0][:260],summon=s)
    for n in names:
        f=D/f'fight-test/{n}.json'; res[n]=json.loads(f.read_text()) if f.exists() else None
        h=D/f'fight-test/{n}.hits.jsonl'; res[n+'_hits']=[(x['t'],x['from'],x['type'],x['raw'],x['final'],x['down']) for x in map(json.loads,h.read_text().splitlines())] if h.exists() else []
    return res
with open(out,'a') as f:
    for p in plan:
        x=fight(p); f.write(json.dumps(x)+'\n'); f.flush()
        a=x['ann'] or {}; h=[q for n in('ann','ben') for q in x.get(n+'_hits',[])]; fin=sorted(q[4] for q in h)
        print(p['act'],p['boss'].split(':')[1],p['kit'],p.get('cls','heavy'),p['mode'],f"x{p.get('players',1)}",'| hp',x['hp'],'left',x['left'],a.get('ended'),'s',a.get('seconds'),'downs',[x[n]['downs'] for n in('ann','ben') if x.get(n)],'hits',len(h),'med',fin[len(fin)//2] if fin else None,'max',fin[-1] if fin else None,'raw',max([q[3] for q in h],default=None),'dealt',round(a.get('dealt',0)),'tp',a.get('teleports'),'wall',x['wall'],a.get('skipped'),flush=True)

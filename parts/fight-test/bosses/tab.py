import json,sys
R={}
for f in sys.argv[1:]:
    for l in open(f):
        x=json.loads(l)
        if 'summon' in x and x['ann']: R[x['act'],x['boss'],x['kit'],x.get('cls','heavy'),x['mode'],x.get('players',1)]=x
for k,x in sorted(R.items()):
    H=x['ann']['maxHealth']; big=[h[4]/H for h in x['ann_hits'] if h[1]==x['boss']]
    s=x['ann']['seconds']; m=x['boss']; b=sorted(big,reverse=True)
    dps=sum(min(1,h[4]/H) for n in('ann','ben') for h in x.get(n+'_hits',[]))/s*60
    tot=sum(x[n]['dealt'] for n in('ann','ben') if x.get(n))
    print(k[0],k[1].split(':')[1][:22].ljust(22),*[str(v)[:5].ljust(5) for v in k[2:]],f"{s:6.0f}s downs {[x[n]['downs'] for n in('ann','ben') if x.get(n)]} hp {x['hp']} left {x['left']:.0f} dealt {tot:.0f} | bars lost/min {dps:4.1f} | biggest {b[0] if b else 0:.0%} med>10% {(lambda q:q[len(q)//2] if q else 0)([v for v in b if v>.1]):.0%} n>10% {len([v for v in b if v>.1])} | maxhp {H:.0f}")

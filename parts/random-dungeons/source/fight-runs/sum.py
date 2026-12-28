import json,sys,glob,collections
D='/tmp/verify-run/dd/fight-test/'
agg={}
for n in sys.argv[1:]:
    for f in sorted(glob.glob(D+n+'.json')):
        o=json.load(open(f)); k=o['name'][:3]
        print(o['name'],o['ended'],round(o['seconds']),'s kills',sum(map(len,o['killTicks'].values())),'downs',o['downs'],'potions',o['potions'],'food',o['food'],'taken',round(o['taken']),'skip',dict(collections.Counter(x.split(':')[1] for x in o['skipped'])))
        a=agg.setdefault(k[:2],{})
        for w,t in o['takenBy'].items():
            b=a.setdefault(w,[0,0,0,0,[],0]); b[0]+=t['hits']; b[1]+=t['total']; b[2]=max(b[2],t['max']); b[3]=max(b[3],t['maxRaw'])
        for w,t in o['killTicks'].items(): a.setdefault(w,[0,0,0,0,[],0])[4]+=t
        for l in open(f[:-5]+'.hits.jsonl'):
            h=json.loads(l)
            if h['down']: a[h['from']][5]+=1
for k,a in agg.items():
    print('==',k,'monster | hits avg max raw | downs | kills, avg seconds')
    for w,b in sorted(a.items(),key=lambda x:-x[1][1]): print(f"{w:48}{b[0]:4}{b[1]/max(b[0],1):6.1f}{b[2]:6.1f}{b[3]:6.1f} |{b[5]:3} |{len(b[4]):3}{sum(b[4])/20/max(len(b[4]),1):6.1f}")

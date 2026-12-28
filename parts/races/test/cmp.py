import json
o=json.load(open('/tmp/verify-run/old/racetest-answer.json'));n=json.load(open('/tmp/verify-run/races/racetest-answer.json'))
f=lambda r:' '.join(f'{k}={v}' for k,v in r.items() if k not in('spell','values','active') and v not in({},0,0.0)) .replace("'",'')
for k in n:
    if k in('types','done'): print(k,'OLD',o.get(k),'\n   NEW',n[k]);continue
    print(k); print('  old',f(o[k])); print('  new',f(n[k]))

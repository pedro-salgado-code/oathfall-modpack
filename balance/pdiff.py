import json,sys
a,b=[json.load(open(f)) for f in sys.argv[1:3]]; d={k:(a[k],b[k]) for k in a if a[k]!=b[k] and "timeout" not in(a[k],b[k])}
print(len(d),"moved of",sum(isinstance(v,list) for v in a.values())); [print(k,*v) for k,v in list(d.items())[:12]]

import re,sys
for n in sys.argv[1:]:
    R=[re.match(r"TT (\w+) ?(\S*) logs=(\d+) left=(\d+) worst=(\d+)",l) for l in open(f"/tmp/w/trees/{n}.txt")]; R=[m for m in R if m]
    t=[m for m in R if m[1]=="TREE"]; full=[m for m in t if int(m[4])<=.05*int(m[3])]; one=[m for m in t if int(m[5])==1]
    print(n,"trees",len(t),"fully felled",len(full),"only one log",len(one)); print("  not full:",[(m[2],m[3],m[4]) for m in t if m not in full][:30])
    big=sorted(t,key=lambda m:-int(m[3]))[:8]; print("  biggest:",[(m[2],m[3],m[4]) for m in big])
    h=[m for m in R if m[1]=="HOUSE"]; print("  houses",len(h),"damaged:",[(m[2],m[3],m[5]) for m in h if int(m[5])>1]); print("  walltree",[(m[3],m[4],m[5]) for m in R if m[1]=="WALLTREE"])

"""fight.py <name> <item> <side|first> [seconds] [slow] [offhand] [tag] : films a held-down attack combo"""
import sys; sys.path.insert(0,'/tmp/w/scripts')
from r import *
a=sys.argv[1:]+['']*7; name,item,view=a[:3]; sec=float(a[3] or 4); sl=float(a[4] or 4); off=a[5] or 'minecraft:air'; tag=a[6] or '{Unbreakable:1b}'
crowd='crowd' in name
do("tp Ann 8 201 8 0 5"); give(item,off,tag)
cam(*([12.2,203.5,7.2,70,23] if view=='side' else []))
foes([(8,10.5),(6.3,11),(9.7,11)]+([(X,Z) for X in range(2,16,2) for Z in (14,16,18)] if crowd else []),ai=int('weight' in name or crowd),kb=0.6 if 'weight' in name else 1)
time.sleep(2); slow(sl); time.sleep(.5)
f=film(W/f"clips/{name}.mkv",sec,sl); time.sleep(.3*sl); x("mousedown",1); time.sleep((sec-.7)*sl); x("mouseup",1); f.wait(); slow(1)

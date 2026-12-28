import sys; sys.path.insert(0,'/tmp/w/scripts')
from r import *
arena(); armor(); give("minecraft:netherite_sword"); foes([(8,11),(6.6,11.6),(9.4,11.6)])
time.sleep(1); do("tp Ann 8 201 8 0 0","advancement grant Ann everything"); time.sleep(14)
x("mousemove",427,240); x("key","F1")

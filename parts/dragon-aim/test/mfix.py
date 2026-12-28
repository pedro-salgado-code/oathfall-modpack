from t2 import *
do("zz","fill -20 199 -20 40 199 40 minecraft:stone","fill -20 200 -20 40 215 40 minecraft:air","tp Ann 8 200 2 0 0")
time.sleep(5)
for i in range(3): melee(f'm{i}')
melee('stick','minecraft:stick')

import json,sys
E3={'p':3,'s':3}; 
def gear(act,ench):
    P,S=ench; n='netherite_' if act==4 else ''
    e=lambda i,l:'{Enchantments:[{id:"minecraft:%s",lvl:%ds}]}'%(i,l) if l else ''
    g={k:f'rogues:{n}berserker_armor_{v}'+e('protection',P) for k,v in dict(head='head',chest='chest',legs='legs',feet='feet').items()}
    g['mainhand']=('rogues:netherite_double_axe' if act==4 else 'rogues:diamond_double_axe')+e('sharpness',S); return g
def job(i,act,ench,mode,pots=8,**k):
    return dict(dim='dimdungeons:dungeon_dimension',pos=[i*256+136.5,55.1,188.5],gear=gear(act,ench),target=dict(box=[i*256,0,i*256+255,255]),mode=mode,potions=pots,food=16,maxTicks=30000,**k)
if __name__=='__main__':
    i,act,P,S,mode,name=sys.argv[1:7]
    json.dump(job(int(i),int(act),(int(P),int(S)),mode),open(f'/tmp/verify-run/dd/fight-test/{name}.job','w'))
    print(f'ft start {name} fight-test/{name}.job')

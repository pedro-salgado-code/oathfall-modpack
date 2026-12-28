"""Gives every weapon the Malfu animations without touching damage, reach, angle, speed or combo rhythm.
make_moves.py <attrs.pkl> <out folder>   (attrs.pkl comes from attrs.py)"""
import sys,json,pickle,pathlib,itertools
A,S,src,M,ms=pickle.load(open(sys.argv[1],'rb')); out=pathlib.Path(sys.argv[2])
def full(k):
    v=A.get(k,{}); a=dict(full(v['parent'])) if v.get('parent') else {}
    a.update({x:y for x,y in (v.get('attributes') or {}).items() if y is not None}); return a
sword=dict(Hr=['one_handed_rl','one_handed_swipe_horizontal_rl_hori'],Hl=['one_handed_lr','one_handed_lr_rleg_lead'],stab=['rapier_lr_stab'],slam=['one_handed_swipe_vertical_rl'],upper=['one_handed_heavy_up_rl'],spin=['one_handed_swipe_horizontal_rl_hori'],cross=['er_sword_double_cross_slash'],dstab=['er_sword_double_stab'])
axe1={**sword,'Hr':['axe_rl','one_handed_heavy_up_rl'],'Hl':['axe_updown_lr','one_handed_heavy_up_lr'],'slam':['axe_updown_rl','one_handed_swipe_vertical_rl']}
dagger={**sword,'Hr':['dagger_rl'],'Hl':['dagger_lr'],'stab':['dagger_lr_stab','dagger_rl_stab']}
clay=dict(Hr=['claymore_hori_rl','claymore_lrl'],Hl=['claymore_hori_lr','claymore_rlr'],stab=['claymore_stab_rl','claymore_stab_lr'],slam=['katana_updown_slash_kendo'],spin=['claymore_rotate_rl'],Vr=['two_handed_slice_rl'],Vl=['two_handed_slice_lr'])
katana={**clay,'Hr':['katana_slash_rl','katana_downup_slash_rl'],'Hl':['katana_slash_lr','katana_downup_slash_lr'],'Vr':['katana_updown_slash_rl','katana_updown_slash_kendo'],'Vl':['katana_updown_slash_lr']}
glaive={**clay,'Hr':['glaive_rl'],'Hl':['glaive_lr'],'Vr':['glaive_updown','glaive_downup_rl'],'Vl':['glaive_downup_lr'],'slam':['glaive_updown'],'stab':['halberd_rl_stab','halberd_lr_stab']}
halberd={**glaive,'Hr':['halberd_rl'],'Hl':['halberd_lr']}
heavyaxe={**clay,'Hr':['greataxe_rl','doubleaxe_hori_rl'],'Hl':['greataxe_lr','doubleaxe_hori_lr'],'spin':['doubleaxe_lrl'],'slam':['doubleaxe_updown_rl']}
hammer={**clay,'Hr':['greathammer_slamslash_rl'],'Hl':['greathammer_slamslash_lr'],'slam':['greathammer_slam_rl','greathammer_slam_lr']}
staff={**glaive,'Hr':['battlestaff_rl','battlestaff_rl_style'],'Hl':['battlestaff_lr'],'stab':['battlestaff_poke'],'spin':['battlestaff_rl_style']}
spear={**halberd,'stab':['spear_stab_lr'],'Hl':['spear_narrow_slash_lr'],'Hr':['spear_narrow_slash_rl']}
trident=dict(stab=['trident_rl_stab','trident_lr_stab','trident_rl_stabup'])
fist={**sword,'punch':['fist_punch','fist_uppercut']}
C=dict(sword=sword,coral_blade=sword,axe=axe1,mace=axe1,berserker_axe=axe1,dagger=dagger,sickle=dagger,soul_knife=dagger,rapier={**sword,'Hl':['rapier_lr'],'Hr':['rapier_rl']},claymore=clay,katana=katana,glaive=glaive,halberd=halberd,heavy_axe=heavyaxe,double_axe=heavyaxe,greataxe=heavyaxe,greathammer=hammer,hammer=hammer,anchor=hammer,staff=staff,battlestaff=staff,spear=spear,trident=trident,scythe=glaive,fist=fist,claw=fist)
K={'one_handed_slash_horizontal_right':'Hr','one_handed_swipe_horizontal_right':'Hr','two_handed_slash_horizontal_right':'Hr','one_handed_slash_horizontal_left':'Hl','two_handed_slash_horizontal_left':'Hl','two_handed_slash_vertical_right':'Vr','two_handed_slash_vertical_left':'Vl','two_handed_slam':'slam','two_handed_slam_heavy':'slam','one_handed_slam':'slam','one_handed_stab':'stab','two_handed_stab_left':'stab','two_handed_stab_right':'stab','two_handed_spin':'spin','dual_handed_slash_cross':'cross','dual_handed_stab':'dstab','one_handed_uppercut_right':'upper','one_handed_punch':'punch'}
KS={'simplyswords:halberd_stab_right':'stab','simplyswords:halberd_slash_vertical_right':'Hr'}
done=changed=0; kept={}
for k in A:
    f=full(k); at=f.get('attacks') or []
    if not at or any('animation' not in a for a in at): continue
    T=C.get(f.get('category'),{}); it={}; new=[]; hit=0
    pick=[]
    for a in at:
        n=a['animation']; kind=KS.get(n) or (K.get(n.split(':')[1]) if n.startswith('bettercombat:') else None)
        pick.append(T.get(kind) if kind else None)
        if not pick[-1]: kept[(f.get('category'),n)]=kept.get((f.get('category'),n),0)+1
    # the same row of hits again, so a second round of the combo looks different while every number repeats
    rounds=max(2 if any(p and len(p)>1 for p in pick) else 1,max((len(p) for p in pick if p),default=1) if len(at)==1 else 1)
    for _ in range(rounds):
        for a,p in zip(at,pick):
            a=dict(a)
            if p:
                key=tuple(p); i=it.get(key,0); it[key]=i+1; a['animation']='malfu_combat_animation:'+p[i%len(p)]; hit=1
            new.append(a)
    if not hit: continue
    old=[{x:y for x,y in a.items() if x!='animation'} for a in at]
    assert [{x:y for x,y in a.items() if x!='animation'} for a in new]==old*rounds
    assert all(a['animation'] in ms or a['animation'] in S for a in new),(k,new)
    f['attacks']=new; ns,p=k.split(':'); q=out/f'data/{ns}/weapon_attributes/{p}.json'; q.parent.mkdir(parents=True,exist_ok=True)
    q.write_text(json.dumps({'attributes':f})); changed+=1
print(changed,'weapons of',len(A)); print('kept as they are:',sorted(kept.items(),key=lambda x:-x[1]))
(out/'pack.mcmeta').write_text('{"pack":{"pack_format":15,"description":"Flashier attack moves, same numbers"}}')

for r in 'human elf dwarf orc giant tiefling fairy lupine faun'.split():
    n,u=chain(r); ex('clear'); s.do(f'elementaryraces set TesterAnn {r}')
    for t in n[:1]*3+n[1:2]*3+n[2:3]+u[:1]: ev('buy '+t)
    s.do(f'setblock 5 201 0 elementary_races:{r}_ritual_altar'); s.do(f'item replace entity TesterAnn weapon.mainhand with elementary_races:{r}_relic'); s.do('tp TesterAnn 5.5 201 1.6 180 30'); time.sleep(.5)
    o=ex('offer '+r); time.sleep(2.5); print(r,ev('state')['eligible'],o,ex('choose '+r)); s.do('setblock 5 201 0 air')

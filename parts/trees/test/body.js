const BP=Java.loadClass('net.minecraft.core.BlockPos'), FPF=Java.loadClass('net.minecraftforge.common.util.FakePlayerFactory');
let run=null;
function logs(l,x,z,r,y0,y1){ var a=[]; for(let y=y0;y<=y1;y++)for(let i=-r;i<=r;i++)for(let k=-r;k<=r;k++){ let b=l.getBlock(x+i,y,z+k); if(b.id!='minecraft:air'&&b.hasTag('minecraft:logs')) a.push([x+i,y,z+k,b.id]); } return a }
function hit(s,p){ let l=s.overworld(), f=FPF.getMinecraft(l); f.setPos(p[0]+2,p[1],p[2]); f.setItemInHand('main_hand',Item.of('minecraft:diamond_axe')); f.gameMode.destroyBlock(new BP(p[0],p[1],p[2])) }
ServerEvents.commandRegistry(e=>{ const C=e.commands; e.register(C.literal('treetest').requires(s=>s.hasPermission(2)).executes(c=>{ run={i:0,t:0,st:0}; return 1 })) })
function step(s,l){
 var nF=FEAT.length, n=nF+HOUSE.length+3; if(run.i>=n){ console.log('TT END'); run=null; return }
 var x=(run.i%16)*80+1000, z=Math.floor(run.i/16)*80+1000, y=100, i=run.i;
 if(run.st==0){ s.runCommandSilent(`forceload add ${x-32} ${z-32} ${x+32} ${z+32}`); run.st=1; run.t=12; return }
 if(run.st==1){ run.t=3;
  s.runCommandSilent(`fill ${x-8} ${y-3} ${z-8} ${x+8} ${y-1} ${z+8} minecraft:${i<nF&&FEAT[i].indexOf('fungus')>0?FEAT[i].split(':')[1].replace('fungus','nylium'):'grass_block'}`);
  if(i<nF) for(var q=0;q<12&&s.runCommandSilent(`place feature ${FEAT[i]} ${x} ${y} ${z}`)<1;q++);
  else if(i<nF+HOUSE.length) s.runCommandSilent(`place template ${HOUSE[i-nF]} ${x-6} ${y} ${z-6}`);
  else { s.runCommandSilent(`place feature minecraft:${['oak','fancy_oak','spruce'][i-nF-HOUSE.length]} ${x} ${y} ${z}`); var w=i-nF-HOUSE.length==2?'spruce':'oak'; s.runCommandSilent(`fill ${x+1} ${y} ${z} ${x+8} ${y+2} ${z} minecraft:${w}_log`); s.runCommandSilent(`fill ${x+1} ${y+3} ${z} ${x+8} ${y+3} ${z+4} minecraft:${w}_planks`) }
  run.st=2; return }
 if(run.st==2){ var a=logs(l,x+(i>=nF?10:0),z+(i>=nF?10:0),i>=nF?22:15,y-3,y+(i>=nF?28:50)); run.a=a;
  if(a.length<2){ console.log(`TT ${i<nF?'TREE '+FEAT[i]:'HOUSE '+HOUSE[i-nF]} none`); run.st=9; return }
  if(i<nF||i>=nF+HOUSE.length){ a.sort((p,q)=>p[1]-q[1]||(Math.abs(p[0]-x)+Math.abs(p[2]-z))-(Math.abs(q[0]-x)+Math.abs(q[2]-z))); var g=a.filter(p=>p[1]>=y)[0]||a[0]; run.p=[g]; } else { run.p=[]; for(var k=0;k<6;k++) run.p.push(a[Math.floor(k*a.length/6)]) }
  run.k=0; run.st=3; run.max=0; run.b=a.length; return }
 if(run.st==3){ if(run.k<run.p.length){ var p=run.p[run.k]; if(!l.getBlock(p[0],p[1],p[2]).hasTag('minecraft:logs')){run.k++;return} hit(s,p); run.st=4; run.t=4; return }
  console.log(`TT ${i<nF?'TREE '+FEAT[i]:i<nF+HOUSE.length?'HOUSE '+HOUSE[i-nF]:'WALLTREE'} logs=${run.a.length} left=${run.b} worst=${run.max}`); run.st=9; return }
 if(run.st==4){ var m=logs(l,x+(i>=nF?10:0),z+(i>=nF?10:0),i>=nF?22:15,y-3,y+(i>=nF?28:50)).length; run.max=Math.max(run.max,run.b-m); run.b=m; run.k++; run.st=3; return }
 if(run.st==9){ s.runCommandSilent(`forceload remove ${x-32} ${z-32} ${x+32} ${z+32}`); run.i++; run.st=0; }
}
ServerEvents.tick(e=>{ if(!run) return; if(run.t>0){run.t--;return}
 try{ step(e.server,e.server.overworld()) }catch(x){ console.log('TT ERR '+run.i+' '+run.st+' '+x); run.i++; run.st=0 } })

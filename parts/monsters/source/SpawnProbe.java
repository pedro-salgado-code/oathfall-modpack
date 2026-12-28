package probe;
import net.minecraft.core.*;import net.minecraft.core.registries.*;import net.minecraft.resources.*;import net.minecraft.server.*;import net.minecraft.server.level.*;
import net.minecraft.world.entity.*;import net.minecraft.world.level.*;import net.minecraft.world.level.biome.*;import net.minecraft.world.level.chunk.*;import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraftforge.common.MinecraftForge;import net.minecraftforge.common.util.*;import net.minecraftforge.event.server.*;import net.minecraftforge.fml.common.Mod;
import java.util.*;import java.io.*;
@Mod("probe") public class Probe{
 public Probe(){MinecraftForge.EVENT_BUS.addListener((ServerStartedEvent e)->{try{run(e.getServer());}catch(Throwable t){t.printStackTrace();}System.out.println("PROBEDONE");});}
 static String id(EntityType<?> t){return BuiltInRegistries.f_256780_.m_7981_(t).toString();}
 static void run(MinecraftServer s)throws Exception{
  PrintWriter w=new PrintWriter("spawns.txt");Registry<Biome> r=s.m_206579_().m_175515_(Registries.f_256952_);
  for(var en:r.m_6579_()){for(MobCategory c:new MobCategory[]{MobCategory.MONSTER,MobCategory.CREATURE,MobCategory.WATER_CREATURE,MobCategory.AMBIENT}){StringBuilder b=new StringBuilder();
   for(MobSpawnSettings.SpawnerData d:en.getValue().m_47518_().m_151798_(c).m_146338_())b.append(id(d.f_48404_)+"="+d.m_142631_().m_146281_()+"="+d.f_48405_+"="+d.f_48406_+",");
   w.println("SPW|"+en.getKey().m_135782_()+"|"+c+"|"+b);}}w.close();
  File g=new File("spawnertest.txt");if(g.exists()){PrintWriter o=new PrintWriter("spawners.txt");ServerLevel lv=s.m_129783_();var src=s.m_129893_().m_81324_();var cmd=s.m_129892_();
   ServerPlayer fp=FakePlayerFactory.getMinecraft(lv);BlockPos q=new BlockPos(8,250,8);fp.m_6034_(8,252,8);((List<ServerPlayer>)(List)lv.m_6907_()).add(fp);lv.m_6325_(0,0);
   cmd.m_230957_(src,"forceload add 0 0 0 0");
   for(String m:new BufferedReader(new FileReader(g)).lines().toList()){
    cmd.m_230957_(src,"fill 3 249 3 13 254 13 stone hollow");
    cmd.m_230957_(src,"setblock 8 250 8 spawner{Delay:0,MinSpawnDelay:0,MaxSpawnDelay:1,SpawnCount:4,MaxNearbyEntities:50,RequiredPlayerRange:32,SpawnRange:4,SpawnData:{entity:{id:\"minecraft:zombie\"},custom_spawn_rules:{block_light_limit:{min_inclusive:0,max_inclusive:15},sky_light_limit:{min_inclusive:0,max_inclusive:15}}},SpawnPotentials:[{weight:1,data:{entity:{id:\""+m+"\"},custom_spawn_rules:{block_light_limit:{min_inclusive:0,max_inclusive:11},sky_light_limit:{min_inclusive:0,max_inclusive:15}}}}]}");
    var be=(net.minecraft.world.level.block.entity.SpawnerBlockEntity)lv.m_7702_(q);String err="";
    try{for(int i=0;i<60;i++)be.m_59801_().m_151311_(lv,q);}catch(Throwable t){err=t.toString();}
    Map<String,Integer> c=new TreeMap<>();List<Entity> all=new ArrayList<>();for(Entity x:lv.m_8583_())if(x.m_20185_()>2&&x.m_20185_()<14&&x.m_20189_()>2&&x.m_20189_()<14&&x.m_20186_()>248)all.add(x);
    for(Entity x:all){c.merge(id(x.m_6095_()),1,Integer::sum);x.m_146870_();}
    o.println(m+" -> "+c+" "+err);o.flush();}
   lv.m_6907_().remove(fp);cmd.m_230957_(src,"fill 3 249 3 13 254 13 air");o.close();}
  File f=new File("simbiomes.txt");if(!f.exists())return;
  PrintWriter o=new PrintWriter("sim.txt");
  for(String l:new BufferedReader(new FileReader(f)).lines().toList()){String[] a=l.split(" ");ServerLevel lv=a[0].equals("nether")?s.m_129880_(Level.f_46429_):s.m_129783_();
   
   var p=lv.m_215069_(h->h.m_203543_().map(k->k.m_135782_().toString().equals(a[1])).orElse(false),new BlockPos(0,64,0),4000,64,64);
   if(p==null){o.println(a[1]+" NOTFOUND");o.flush();continue;}
   BlockPos q=p.getFirst();int cx=q.m_123341_()>>4,cz=q.m_123343_()>>4;
   int y=a[0].equals("nether")?q.m_123342_():lv.m_6325_(cx,cz).m_5885_(Heightmap.Types.MOTION_BLOCKING,8,8)+1;
   ServerPlayer fp=FakePlayerFactory.getMinecraft(lv);fp.m_6034_(cx*16+8,y,cz*16+8);((List<ServerPlayer>)(List)lv.m_6907_()).add(fp);
   for(int time:new int[]{18000,6000}){lv.m_8615_(time);lv.m_46465_();
   Map<String,Integer> surf=new TreeMap<>(),cave=new TreeMap<>();List<LevelChunk> ch=new ArrayList<>();
   for(int i=-4;i<=4;i++)for(int j=-4;j<=4;j++)ch.add(lv.m_6325_(cx+i,cz+j));
   long t0=System.currentTimeMillis();
   for(int k=0;k<4000&&System.currentTimeMillis()-t0<5000;k++)for(LevelChunk c:ch)NaturalSpawner.m_47045_(MobCategory.MONSTER,lv,c,(t,bp,x)->true,(m,x)->{
     int top=lv.m_6924_(Heightmap.Types.MOTION_BLOCKING,(int)Math.floor(m.m_20185_()),(int)Math.floor(m.m_20189_()));
     (m.m_20186_()>=top-6?surf:cave).merge(id(m.m_6095_()),1,Integer::sum);m.m_146870_();});
   o.println(a[1]+"@"+time+"|surface|"+surf);o.println(a[1]+"@"+time+"|caves|"+cave);o.flush();}
   lv.m_6907_().remove(fp);}
  o.close();
 }}

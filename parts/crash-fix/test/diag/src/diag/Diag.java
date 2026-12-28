package diag;
import java.util.*; import java.util.concurrent.*;
import net.minecraft.util.RandomSource;
@net.minecraftforge.fml.common.Mod("diag")
public class Diag {
  static volatile boolean ON; static final java.util.concurrent.atomic.AtomicLong BAD = new java.util.concurrent.atomic.AtomicLong();
  public Diag() { net.minecraftforge.common.MinecraftForge.EVENT_BUS.addListener((net.minecraftforge.event.TickEvent.ServerTickEvent e) -> {
    if (e.phase == net.minecraftforge.event.TickEvent.Phase.END && e.getServer().m_129921_() % 400 == 0) sizes(e.getServer());
    if (ON) for (int i = 0; i < 20000; i++) T.get(0).m_188503_(5); }); }
  static final List<RandomSource> T = new CopyOnWriteArrayList<>();
  static final Map<String,Integer> SEEN = new ConcurrentHashMap<>();
  public static void track(RandomSource r) {
    T.add(r); System.out.println("DIAG tracking " + r.getClass().getName());
    if (T.size() > 1) return;
    Thread t = new Thread(() -> { try { while (!new java.io.File("hammer-on").exists()) Thread.sleep(200);
      System.out.println("DIAG hammer on"); ON = true; long n = 0; long end = System.currentTimeMillis() + 30000;
      while (System.currentTimeMillis() < end) { try { r.m_188503_(5); n++; } catch (Throwable e) { BAD.incrementAndGet(); } }
 ON = false;      System.out.println("DIAG hammer done " + n + " refused " + BAD); } catch (Throwable e) { e.printStackTrace(); } }, "hammer");
    t.setDaemon(true); t.start();
  }
  public static void hit(Object r) {
    String th = Thread.currentThread().getName();
    if (th.equals("Server thread") || th.equals("hammer")) return;
    boolean mine = false; for (RandomSource x : T) if (x == r) { mine = true; break; }
    if (!mine) return;
    StringBuilder b = new StringBuilder(); int i = 0;
    for (StackTraceElement e : new Throwable().getStackTrace()) { if (i++ < 2) continue; if (i > 16) break; b.append("\n    ").append(e.getClassName()).append('.').append(e.getMethodName()).append(':').append(e.getLineNumber()); }
    if (SEEN.merge(b.toString(), 1, Integer::sum) == 1) System.out.println("DIAG OFFTHREAD " + th + b);
  }
  static void sizes(net.minecraft.server.MinecraftServer s) { try {
    Object m = s.m_129783_().m_7726_().f_8325_; StringBuilder b = new StringBuilder("DIAG SIZES nosave=" + s.m_129783_().m_7441_() + " tick=" + s.m_129921_());
    for (var f : net.minecraft.server.level.ChunkMap.class.getDeclaredFields()) { f.setAccessible(true); Object v = f.get(java.lang.reflect.Modifier.isStatic(f.getModifiers()) ? null : m);
      if (v instanceof java.util.Collection<?> c) b.append(' ').append(f.getName()).append('=').append(c.size()); else if (v instanceof java.util.Map<?,?> c) b.append(' ').append(f.getName()).append('=').append(c.size()); }
    System.out.println(b); } catch (Throwable e) { System.out.println("DIAG SIZES " + e); } }
}

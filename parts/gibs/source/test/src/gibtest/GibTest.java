package gibtest;
import java.lang.reflect.Field;
import java.nio.file.*;
import java.util.*;
import net.minecraft.client.*;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.fml.common.Mod;

/** Test only: /tmp/t/tps holds the client tick rate (slow motion); a line per second goes to /tmp/t/frames.csv */
@Mod("gibtest")
public class GibTest {
  long last, second; double worst; int frames, ticks; long tickStart, tickSum, tickWorst; float rate = 20; List<?> gibs; Field timer;
  public GibTest() {
    MinecraftForge.EVENT_BUS.addListener(this::frame);
    MinecraftForge.EVENT_BUS.addListener(this::tick);
  }
  void tick(TickEvent.ClientTickEvent e) {
    if (e.phase == TickEvent.Phase.START) { tickStart = System.nanoTime(); try { pieces(); } catch (Exception x) { x.printStackTrace(); } return; }
    long t = System.nanoTime() - tickStart; tickSum += t; tickWorst = Math.max(tickWorst, t); ticks++;
  }
  final java.util.Set<Object> seen = java.util.Collections.newSetFromMap(new WeakHashMap<>()); boolean listed; long clientTick;
  /** One line per new piece: tick, x, y, z. And once a list of everything that lives. */
  void pieces() throws Exception {
    clientTick++;
    if (!listed) { listed = true; StringBuilder b = new StringBuilder();
      for (var t : net.minecraft.core.registries.BuiltInRegistries.f_256780_) if (net.minecraft.world.entity.ai.attributes.DefaultAttributes.m_22301_(t)) b.append(net.minecraft.core.registries.BuiltInRegistries.f_256780_.m_7981_(t)).append(',').append(t.m_20674_()).append('\n');
      Files.writeString(Path.of("/tmp/t/types.csv"), b.toString()); }
    if (gibs == null) return; StringBuilder b = new StringBuilder();
    for (Object g : gibs) if (seen.add(g)) { b.append(clientTick); for (String n : new String[]{"x","y","z"}) b.append(',').append(String.format(Locale.ROOT, "%.2f", g.getClass().getField(n).getDouble(g))); b.append('\n'); }
    if (b.length() > 0) Files.writeString(Path.of("/tmp/t/pieces.csv"), b.toString(), StandardOpenOption.CREATE, StandardOpenOption.APPEND);
  }
  void frame(TickEvent.RenderTickEvent e) {
    if (e.phase != TickEvent.Phase.END) return;
    long now = System.nanoTime();
    if (last != 0) worst = Math.max(worst, (now - last) / 1e6);
    last = now; frames++;
    if (now - second < 1e9) return;
    try {
      if (gibs == null) try {
        Field f = Class.forName("fonnymunkey.gibbed.client.gib.GibManager").getDeclaredField("GIBS"); f.setAccessible(true); gibs = (List<?>) f.get(null);
      } catch (ClassNotFoundException x) { gibs = List.of(); }
      Files.writeString(Path.of("/tmp/t/frames.csv"), String.format(Locale.ROOT, "%d,%d,%.0f,%d,%.2f,%.2f%n", System.currentTimeMillis() / 1000, frames, worst, gibs.size(), tickSum / 1e6 / Math.max(1, ticks), tickWorst / 1e6), StandardOpenOption.CREATE, StandardOpenOption.APPEND);
      Path q = Path.of("/tmp/t/chance");
      if (Files.exists(q)) try { Object c = Class.forName("fonnymunkey.gibbed.config.ConfigHandler").getField("CONFIG").get(null), g = c.getClass().getField("GENERAL").get(c); g.getClass().getField("entityGibChance").setInt(g, Integer.parseInt(Files.readString(q).trim())); } catch (ClassNotFoundException x) { }
      Path p = Path.of("/tmp/t/tps");
      float want = Files.exists(p) ? Float.parseFloat(Files.readString(p).trim()) : 20;
      if (want != rate) {
        if (timer == null) for (Field f : Minecraft.class.getDeclaredFields()) if (f.getType() == net.minecraft.client.Timer.class) { f.setAccessible(true); timer = f; }
        timer.set(Minecraft.m_91087_(), new net.minecraft.client.Timer(want, System.nanoTime() / 1000000L)); rate = want;
      }
    } catch (Exception x) { x.printStackTrace(); }
    second = now; frames = ticks = 0; worst = 0; tickSum = tickWorst = 0;
  }
}

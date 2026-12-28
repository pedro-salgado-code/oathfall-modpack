package oathfall.days;

import com.mojang.logging.LogUtils;
import java.io.IOException;
import java.io.Reader;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Properties;
import net.minecraft.network.protocol.game.ClientboundSetTimePacket;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.GameRules;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.loading.FMLPaths;

@Mod("oathfall_days")
public class OathfallDays {
  private static final int HALF = 12000, TICKS_PER_MINUTE = 1200, LOOK_AT_FILE = 100;
  private static final String DEFAULT = """
      # How many real minutes the day (sunrise to sunset) and the night last. Normal Minecraft: 10 and 10.
      # Save this file and the server uses the new numbers within 5 seconds, without a restart.
      dayMinutes=20
      nightMinutes=20
      """;

  private static double dayMinutes = 20, nightMinutes = 20;
  private static double carry;
  private static long lastSent = -1;
  private static String lastText;

  public OathfallDays() {
    readFile();
    MinecraftForge.EVENT_BUS.register(this);
  }

  /** Forge's own watching of settings files missed changes in this pack, so the file is simply read again. */
  private static void readFile() {
    Path file = FMLPaths.CONFIGDIR.get().resolve("oathfall_days.properties");
    try {
      if (!Files.exists(file)) Files.writeString(file, DEFAULT);
      String text = Files.readString(file);
      if (text.equals(lastText)) return;
      lastText = text;
      Properties p = new Properties();
      try (Reader r = new java.io.StringReader(text)) {
        p.load(r);
      }
      double day = minutes(p, "dayMinutes"), night = minutes(p, "nightMinutes");
      dayMinutes = day;
      nightMinutes = night;
      LogUtils.getLogger().info("Oathfall Days: the day lasts {} minutes and the night {}", day, night);
    } catch (IOException | IllegalArgumentException e) {
      LogUtils.getLogger().warn("Oathfall Days: config/oathfall_days.properties can't be used, so the lengths stay as they were: {}", e.toString());
    }
  }

  private static double minutes(Properties p, String key) {
    double v = Double.parseDouble(p.getProperty(key, "20").trim());
    if (!(v >= 1 && v <= 1000)) throw new IllegalArgumentException(key + " must be from 1 to 1000");
    return v;
  }

  private static double speed(long dayTime) {
    return HALF / ((Math.floorMod(dayTime, 2L * HALF) < HALF ? dayMinutes : nightMinutes) * TICKS_PER_MINUTE);
  }

  /** How far the sun moves in this game tick. Normal Minecraft: always 1. */
  public static long step(long dayTime) {
    carry += speed(dayTime);
    long whole = (long) carry;
    carry -= whole;
    return whole;
  }

  /** True when players in this world must not move the sun by themselves. The Aether keeps its own, already longer day. */
  public static boolean guided(ServerLevel level) {
    long time = level.m_7654_().m_129783_().m_46468_();
    return level.m_46468_() == time && speed(time) != 1;
  }

  /**
   * A player's game moves the sun by itself at the normal speed. So it is told that the sun stands still (here and in
   * StillSunMixin), and gets every new position from here. That keeps the sky smooth without a mod on the player's side.
   */
  @SubscribeEvent
  public void afterTick(TickEvent.ServerTickEvent event) {
    if (event.phase != TickEvent.Phase.END) return;
    MinecraftServer server = event.getServer();
    if (server.m_129921_() % LOOK_AT_FILE == 0) readFile();
    ServerLevel overworld = server.m_129783_();
    long time = overworld.m_46468_();
    if (time == lastSent || !overworld.m_46469_().m_46207_(GameRules.f_46140_)) return;
    lastSent = time;
    ClientboundSetTimePacket packet = new ClientboundSetTimePacket(overworld.m_46467_(), time, false);
    for (ServerLevel level : server.m_129785_()) {
      if (guided(level)) level.m_6907_().forEach(p -> p.f_8906_.m_9829_(packet));
    }
  }
}

package oathfall.fruits;

import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.entity.LivingEntity;

/**
 * Which move is at work right now on the server's thread. The mod's damage only says the element. Its moves run as effects on the player
 * and as tasks for later, so an effect's tick sets the source (EffectSourceMixin) and a task remembers it (TaskSourceMixin).
 */
public record MoveSource(UUID player, int move, int part) {
  /** Parts of a move that an upgrade can change alone. */
  public static final int START = 0, RINGS = 1, FINISH = 9;

  private static final Pattern PLACE = Pattern.compile("\\.movesets\\.Elementos\\.\\w+\\.Ab(\\d)");
  private static final Map<Class<?>, Integer> MOVES = new ConcurrentHashMap<>();
  private static MoveSource current;

  public static MoveSource current() {
    return current;
  }

  public static void set(MoveSource source) {
    current = source;
  }

  public static MoveSource ofEffect(MobEffect effect, LivingEntity entity, int amplifier) {
    if (!(entity instanceof ServerPlayer)) return null;
    int move = MOVES.computeIfAbsent(effect.getClass(), type -> {
      Matcher place = PLACE.matcher(type.getName());
      return place.find() ? Integer.parseInt(place.group(1)) : 0;
    });
    return move == 0 ? null : new MoveSource(entity.getUUID(), move, amplifier);
  }

  /** The move is at its last part from here on. */
  public static void finish() {
    if (current != null) current = new MoveSource(current.player, current.move, FINISH);
  }

  public static Runnable remember(Runnable task) {
    MoveSource source = current;
    if (source == null) return task;
    return () -> {
      MoveSource before = current;
      current = source;
      try {
        task.run();
      } finally {
        current = before;
      }
    };
  }

  boolean of(ServerPlayer other) {
    return player.equals(other.getUUID());
  }
}

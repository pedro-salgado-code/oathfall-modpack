package oathfall.fruits;

import java.lang.reflect.Field;
import java.util.HashSet;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraftforge.server.ServerLifecycleHooks;
import spmovesets.spmovesets.entities.GoofyGoblin;
import spmovesets.spmovesets.movesets.artifacts.SummonBond;

/**
 * Which move a hit comes from, and whose it is. The mod's damage only says the element, but each move has its own package, Ab1 to Ab7, so
 * the code that is running at the moment of the hit tells the move. `within` holds the names of the mod's methods that led to the hit, alone and
 * with their class.
 */
public record MoveHit(int move, Set<String> within) {
  private static final Pattern PLACE = Pattern.compile("\\.movesets\\.Elementos\\.(\\w+\\.(?:ModoDemonio\\.)?(?:Ab(\\d+)|\\w+)).*");
  private static final Pattern LAMBDA = Pattern.compile("lambda\\$(\\w+)\\$\\d+");
  /** Packages whose number is not that of the key. As a demon Goddy has other moves on keys 1 to 4. */
  private static final Map<String, Integer> OTHERS = Map.of("Goddy.ManoDeDios", 7, "Goddy.ModoDemonio.Ab8", 1, "Goddy.ModoDemonio.Ab9", 2,
      "Goddy.ModoDemonio.Ab10", 3, "Goddy.Ab7", 4, "Nita.FusionEffect", 1);
  private static final StackWalker WALKER = StackWalker.getInstance();
  /** What the mod's own classes call the player they work for. */
  private static final Set<String> OWNERS = Set.of("player", "caster", "owner", "ownerUUID", "casterId");
  private static final Map<Class<?>, Optional<Field>> OWNER_OF = new ConcurrentHashMap<>();

  /** The move at work right now. Move 0 is none that we know. */
  static MoveHit now() {
    return WALKER.walk(frames -> {
      int move = 0;
      Set<String> within = new HashSet<>();
      for (var frame : (Iterable<StackWalker.StackFrame>) frames::iterator) {
        int here = moveOf(frame.getClassName());
        if (here == 0 || move != 0 && here != move) continue;
        move = here;
        Matcher lambda = LAMBDA.matcher(frame.getMethodName());
        String method = lambda.matches() ? lambda.group(1) : frame.getMethodName(), type = frame.getClassName();
        within.add(method);
        within.add(type.substring(type.lastIndexOf('.') + 1) + "." + method);
      }
      return new MoveHit(within.contains("FrydaStep.hit") ? dashMove : move, within);
    });
  }

  /** Fryda's moves 4 and 5 hit with the code of her first. A dash carries a piece of the code that started it, and that one tells. */
  private static int dashMove;

  public static void dashHits(Object dash) {
    try {
      Field start = dash.getClass().getDeclaredField("onHit");
      start.setAccessible(true);
      dashMove = moveOf(start.get(dash).getClass().getName());
    } catch (ReflectiveOperationException e) {
      throw new IllegalStateException("SPMovesets has changed how Fryda's dashes work", e);
    }
  }

  private static int moveOf(String type) {
    int start = type.indexOf(".movesets.Elementos.");
    if (start < 0) return 0;
    Matcher place = PLACE.matcher(type.substring(start));
    if (!place.matches()) return 0;
    Integer other = OTHERS.get(place.group(1));
    return other != null ? other : place.group(2) == null ? 0 : Integer.parseInt(place.group(2));
  }

  /** The hit of a summon that fights by itself: the goblin, or a skeleton, which says in a tag which move called it. */
  static MoveHit ofSummon(DamageSource source) {
    Entity summon = source.getEntity();
    if (summon instanceof GoofyGoblin) return new MoveHit(1, Set.of());
    if (summon != null) for (int move : new int[] {1, 3, 6}) if (summon.getTags().contains("darky_ab" + move)) return new MoveHit(move, Set.of());
    return now();
  }

  /** The player behind something the mod works with: a player, their id, their summon, or a note of the mod about a move. */
  static ServerPlayer owner(Object who) {
    if (who instanceof ServerPlayer player) return player;
    if (who instanceof UUID id) {
      var server = ServerLifecycleHooks.getCurrentServer();
      return server == null ? null : server.getPlayerList().getPlayer(id);
    }
    if (who == null) return null;
    ServerPlayer behind = who instanceof Entity entity ? SummonBond.ownerOf(entity) : null;
    if (behind != null) return behind;
    Field field = OWNER_OF.computeIfAbsent(who.getClass(), MoveHit::ownerField).orElse(null);
    try {
      Object owner = field == null ? null : field.get(who);
      return owner instanceof UUID || owner instanceof ServerPlayer ? owner(owner) : null;
    } catch (IllegalAccessException e) {
      return null;
    }
  }

  private static Optional<Field> ownerField(Class<?> type) {
    if (!type.getName().startsWith("spmovesets.")) return Optional.empty();
    for (Field field : type.getDeclaredFields())
      if (OWNERS.contains(field.getName())) {
        field.setAccessible(true);
        return Optional.of(field);
      }
    return Optional.empty();
  }
}

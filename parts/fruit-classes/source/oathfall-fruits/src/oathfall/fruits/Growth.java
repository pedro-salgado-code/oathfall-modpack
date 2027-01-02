package oathfall.fruits;

import com.google.gson.Gson;
import com.google.gson.reflect.TypeToken;
import dev.latvian.mods.kubejs.core.WithPersistentData;
import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.player.Player;
import spmovesets.spmovesets.movesets.artifacts.ArtifactType;
import spmovesets.spmovesets.movesets.progression.FruitAbilityRegistry;

/**
 * How a fruit grows, from the different bosses its player has beaten. Moves come in Acts 1 to 3: one for every two bosses,
 * up to four in Act 1, all but the last in Act 2, and the last from an Act 3 boss. From Act 3 on every fruit boss awakens
 * one move, in order, twice around. oathfall_fruits.js keeps the list of beaten bosses and asks here what it is worth.
 */
public class Growth {
  public static final int START_MOVES = 2, BOSSES_PER_MOVE = 2, ACT_1_MOVES = 4, LAST_MOVE_ACT = 3, MOST_LEVELS = 2, MOST_POINTS = 5;
  private static final String FRUIT_BOSS = "spmovesets:";

  /** Every boss that counts, and its act. Written by gen.py. */
  private static final Map<String, Integer> ACT_OF = read("/oathfall_fruits/bosses.json");
  /** The mod waits by a move's name, not its number. */
  private static final Map<String, Integer> MOVE_OF = new HashMap<>();
  private static final Map<String, List<String>> WAITS = new HashMap<>();

  static {
    for (String fruit : FruitPower.FRUITS)
      for (int move = 1; move <= FruitAbilityRegistry.maxTier(fruit); move++) name(fruit, move, FruitAbilityRegistry.ability(fruit, move).iconId());
    // names that are not in the mod's list of moves
    name("nebu", 3, "mist_paso");
    name("pyro", 6, "pyro_ab6_wheel");
    name("pyro", 6, "pyro_ab6_sky");
    name("goddy", 1, "god_demon_x_slash");
    name("goddy", 2, "god_demon_dash");
    name("goddy", 3, "god_crescent_x");
    name("goddy", 4, "god_dark_pinnacle");
  }

  private static void name(String fruit, int move, String name) {
    MOVE_OF.put(name, move);
    WAITS.computeIfAbsent(fruit + move, key -> new ArrayList<>()).add(name);
  }

  private static Map<String, Integer> read(String file) {
    try (var in = new InputStreamReader(Growth.class.getResourceAsStream(file), StandardCharsets.UTF_8)) {
      return new Gson().fromJson(in, new TypeToken<Map<String, Integer>>() {}.getType());
    } catch (IOException e) {
      throw new IllegalStateException(file, e);
    }
  }

  /** What the scripts remember about the player. It is not in the player's own persistent data. */
  private static CompoundTag data(Player player) {
    return ((WithPersistentData) player).kjs$getPersistentData();
  }

  private static List<String> words(Player player, String key) {
    String text = data(player).getString(key);
    return text.isEmpty() ? List.of() : List.of(text.split(" "));
  }

  private static List<String> beaten(Player player) {
    return words(player, "fruit_bosses");
  }

  public static boolean counts(String boss) {
    return ACT_OF.containsKey(boss);
  }

  public static boolean isFruitBoss(String boss) {
    return boss.startsWith(FRUIT_BOSS) && counts(boss);
  }

  private static int bestAct(Player player) {
    return beaten(player).stream().mapToInt(boss -> ACT_OF.getOrDefault(boss, 1)).max().orElse(1);
  }

  private static int all(Player player) {
    return Math.max(1, FruitAbilityRegistry.maxTier(data(player).getString("fruit")));
  }

  private static int allowed(Player player) {
    int act = bestAct(player), all = all(player);
    return act >= LAST_MOVE_ACT ? all : act == 1 ? ACT_1_MOVES : all - 1;
  }

  /** The moves the player has earned. */
  public static int moves(Player player) {
    int test = data(player).getInt("fruit_test");
    if (test > 0) return Math.min(test, all(player));
    return Math.min(allowed(player), START_MOVES + beaten(player).size() / BOSSES_PER_MOVE);
  }

  /** What the bar in the abilities menu shows. A move that waits for a later act is one boss away. */
  public static int towardsNextMove(Player player) {
    int bosses = beaten(player).size();
    return START_MOVES + bosses / BOSSES_PER_MOVE > allowed(player) ? BOSSES_PER_MOVE - 1 : bosses % BOSSES_PER_MOVE;
  }

  /** Points for the fruit trees alone: one for every two different bosses, as the moves come. */
  public static int points(Player player) {
    return Math.min(MOST_POINTS, beaten(player).size() / BOSSES_PER_MOVE);
  }

  /** Different bosses to beat before this move is yours. */
  static int bossesFor(int move) {
    return Math.max(0, move - START_MOVES) * BOSSES_PER_MOVE;
  }

  /** What it takes to get a move, in words. */
  static String how(int move, int all) {
    if (move <= START_MOVES) return "From the start";
    return bossesFor(move) + " bosses" + (move == all ? ", one of them from Act " + LAST_MOVE_ACT : move > ACT_1_MOVES ? ", one of them from Act 2" : "");
  }

  /** How many times a move has awakened so far, all moves together. */
  public static int awakenings(Player player) {
    int test = data(player).getInt("fruit_awaken_test");
    long bosses = test > 0 ? test : beaten(player).stream().filter(boss -> isFruitBoss(boss) && ACT_OF.get(boss) >= LAST_MOVE_ACT).count();
    return (int) Math.min(bosses, (long) all(player) * MOST_LEVELS);
  }

  /** 0, 1 or 2: how often this move has awakened, when the fruit has so many moves. */
  static int level(int awakenings, int move, int all) {
    return awakenings < move ? 0 : Math.min(MOST_LEVELS, 1 + (awakenings - move) / all);
  }

  /** The move that the latest awakening went to, as the mod names it: its Spanish name is the key of the translation. */
  public static String latest(Player player) {
    int count = awakenings(player);
    return count == 0 ? "" : FruitAbilityRegistry.ability(data(player).getString("fruit"), (count - 1) % all(player) + 1).name();
  }

  /** The number of the move that waits by this name, 0 when we don't know it. */
  static int moveOf(String name) {
    return MOVE_OF.getOrDefault(name, 0);
  }

  /** Every name that a move of a fruit waits by. */
  static List<String> waitsOf(String fruit, int move) {
    return WAITS.getOrDefault(fruit + move, List.of());
  }

  /** How much longer or shorter the player waits for a move. */
  public static double wait(ServerPlayer player, String name) {
    double haste = FruitPower.quickness(player);
    Integer move = MOVE_OF.get(name);
    if (move == null && OathfallFruits.settings().logHits) OathfallFruits.LOG.info("No move is called {}", name);
    int level = move == null ? 0 : level(awakenings(player), move, all(player));
    return (level == 0 ? 1 : OathfallFruits.settings().awakenedWait[level - 1]) / haste;
  }

  /** What awakenings add to the damage of every move. */
  static double strength(ServerPlayer player) {
    return 1 + OathfallFruits.settings().awakenedPower * awakenings(player);
  }

  /** A rune for a first win: one the player never got, best one that suits their fruit. Empty when they had all of them. */
  public static String nextRune(ServerPlayer player) {
    List<String> had = words(player, "fruit_runes");
    String fruit = data(player).getString("fruit").toLowerCase(Locale.ROOT);
    List<ArtifactType> open = new ArrayList<>(), suits = new ArrayList<>();
    for (ArtifactType rune : ArtifactType.values()) {
      if (had.contains(rune.id)) continue;
      open.add(rune);
      if (rune.affinity.isNone() || rune.affinity.includes(fruit)) suits.add(rune);
    }
    List<ArtifactType> pool = suits.isEmpty() ? open : suits;
    return pool.isEmpty() ? "" : pool.get(player.getRandom().nextInt(pool.size())).id;
  }
}

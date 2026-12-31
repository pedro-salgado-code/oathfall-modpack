package oathfall.fruits;

import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.stream.Collectors;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.event.server.ServerStartingEvent;
import net.minecraftforge.event.server.ServerStoppedEvent;
import net.puffish.skillsmod.api.Category;
import net.puffish.skillsmod.api.Skill;
import net.puffish.skillsmod.api.SkillsAPI;
import net.skill_tree_rpgs.utils.SkillHelper;
import spmovesets.spmovesets.movesets.artifacts.CastContext;
import spmovesets.spmovesets.movesets.FruitUtils;
import spmovesets.spmovesets.movesets.cooldowns.CooldownManager;

/**
 * The trees of the fruits: one for each, and a player sees only that of the fruit they have. The trees and their texts are in
 * fruit_trees.py, what an upgrade does is here and in the LectroMoves mixins. The first point goes to the fruit, the next to Weapon and
 * Body, and so on. Every fruit's tree gets the same points, so changing fruit costs nothing and each tree is kept as it was.
 */
public final class FruitTree {
  /** The fruits that have a tree. */
  private static final List<String> TREES = List.of("lectro");
  private static final ResourceLocation GENERAL = new ResourceLocation("skill_tree_rpgs", "weapon_skills"), SHARE = new ResourceLocation("oathfall_fruits", "share");

  private static final int SECOND = 20;
  private static final double POWER = 0.08, SEED = 0.04, SOONER = 0.05, CHEAPER = 0.05;
  /** A second use waits this long, so one press never spends both. */
  private static final long BETWEEN_CHARGES = 25;
  private static final int MOST_OVERRUN = 8, OVERLOAD_TIME = 5 * SECOND, SPEED_TIME = 4 * SECOND, FULL_STATIC = 5;

  private static final class State {
    Set<String> upgrades = Set.of();
    /** For a move with two charges: when both are back. */
    final Map<String, Long> full = new HashMap<>();
    int overrun, overload;
  }

  private static final Map<UUID, State> STATES = new HashMap<>();

  private FruitTree() {}

  static void register() {
    SkillsAPI.registerSkillUnlockEvent((player, category, skill) -> read(player));
    SkillsAPI.registerSkillLockEvent((player, category, skill) -> read(player));
    MinecraftForge.EVENT_BUS.addListener((TickEvent.PlayerTickEvent event) -> {
      if (event.phase == TickEvent.Phase.END && event.player instanceof ServerPlayer player && player.tickCount % SECOND == 0) share(player);
    });
    MinecraftForge.EVENT_BUS.addListener((PlayerEvent.PlayerLoggedOutEvent event) -> STATES.remove(event.getEntity().getUUID()));
    MinecraftForge.EVENT_BUS.addListener((ServerStartingEvent event) -> {   // the Orb of Oblivion gives these points back too
      for (String fruit : TREES) if (!SkillHelper.RESET_CATEGORIES.contains(id(fruit))) SkillHelper.RESET_CATEGORIES.add(id(fruit));
    });
    MinecraftForge.EVENT_BUS.addListener((ServerStoppedEvent event) -> STATES.clear());
  }

  private static ResourceLocation id(String fruit) {
    return new ResourceLocation("oathfall_fruits", fruit);
  }

  private static State state(ServerPlayer player) {
    return STATES.computeIfAbsent(player.getUUID(), id -> new State());
  }

  private static String fruit(ServerPlayer player) {
    String fruit = FruitUtils.getPlayerFruitType(player);
    return fruit == null ? "" : fruit.toLowerCase(java.util.Locale.ROOT);
  }

  private static void read(ServerPlayer player) {
    String fruit = fruit(player);
    Category tree = TREES.contains(fruit) ? SkillsAPI.getCategory(id(fruit)).orElse(null) : null;
    state(player).upgrades = tree == null || !tree.isUnlocked(player) ? Set.of()
        : tree.streamUnlockedSkills(player).map(Skill::getId).collect(Collectors.toCollection(HashSet::new));
  }

  /** Shows the tree of the player's fruit and shares out the points. Weapon and Body is where they are earned. */
  private static void share(ServerPlayer player) {
    Category general = SkillsAPI.getCategory(GENERAL).orElse(null);
    if (general == null) return;
    String fruit = fruit(player);
    int earned = general.getPointsTotal(player) - general.getPoints(player, SHARE), forFruit = (earned + 1) / 2;
    if (general.getPoints(player, SHARE) != -forFruit) general.setPointsSilently(player, SHARE, -forFruit);
    for (String name : TREES) SkillsAPI.getCategory(id(name)).ifPresent(tree -> {
      if (tree.getPoints(player, SHARE) != forFruit) tree.setPointsSilently(player, SHARE, forFruit);
      boolean own = name.equals(fruit);
      if (own && !tree.isUnlocked(player)) tree.unlock(player);
      if (!own && tree.isUnlocked(player)) tree.lock(player);
    });
    read(player);
  }

  public static boolean has(ServerPlayer player, String upgrade) {
    return state(player).upgrades.contains(upgrade);
  }

  /** What the tree adds to the hit of a move, as a share of it. */
  static double hit(ServerPlayer player) {
    State state = state(player);
    if (state.upgrades.isEmpty()) return 0;
    MoveSource source = MoveSource.current();
    double more = state.upgrades.contains("lectro_seed") ? SEED : 0;
    if (state.overload > player.server.getTickCount()) more += 0.2;
    if (source == null || !source.of(player)) return more;
    for (int step = 1; step <= 2; step++) if (state.upgrades.contains("lectro_" + source.move() + "_power_" + step)) more += POWER;
    if (source.move() == 2 && source.part() == MoveSource.RINGS && has(player, "lectro_rings")) more += 0.25;
    if (source.move() == 3 && source.part() == MoveSource.FINISH && has(player, "lectro_meteor")) more += 0.25;
    if (source.move() == 6 && source.part() == MoveSource.FINISH && has(player, "lectro_critical")) more += 0.25;
    if (source.move() == 3 && source.part() == MoveSource.START && has(player, "lectro_overrun") && state.overrun < MOST_OVERRUN) {
      state.overrun++;
      sooner(player, state, "electric_charge", SECOND);
    }
    return more;
  }

  private static void sooner(ServerPlayer player, State state, String move, long ticks) {
    state.full.computeIfPresent(move, (name, full) -> full - ticks);
    CooldownManager.shorten(player, move, ticks);
  }

  /** A move started and its energy is paid. */
  static void moveStarted(ServerPlayer player) {
    State state = state(player);
    CastContext.Press press = CastContext.current(player);
    if (press != null && press.slot == 3) state.overrun = 0;
    if (state.upgrades.contains("lectro_twin")) player.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SPEED, SPEED_TIME, 0, false, false));
  }

  static double cost(ServerPlayer player) {
    double cost = has(player, "lectro_storm") ? 1 - CHEAPER : 1;
    CastContext.Press press = CastContext.current(player);
    return press != null && press.slot == 2 && has(player, "lectro_fourth") ? cost * 0.75 : cost;
  }

  /** How long the player waits for a move, after everything else that changes it. */
  public static long wait(ServerPlayer player, String move, long now, long wait) {
    long changed = changed(player, move, now, wait);
    if (OathfallFruits.settings().logHits) OathfallFruits.LOG.info("{} waits {} ticks for {}, {} without the tree", player.getScoreboardName(), changed, move, wait);
    return changed;
  }

  private static long changed(ServerPlayer player, String move, long now, long wait) {
    State state = state(player);
    if (wait <= 0 || state.upgrades.isEmpty()) return wait;
    if (state.upgrades.contains("lectro_flash")) wait = Math.round(wait * (1 - SOONER));
    if (move.equals("electric_cannon") && player.isShiftKeyDown() && has(player, "lectro_rings")) wait = Math.round(wait * 0.75);
    boolean two = move.equals("thunder_clap") && has(player, "lectro_double") || move.equals("electric_charge") && has(player, "lectro_twin");
    if (!two) return wait;
    long full = Math.max(now, state.full.getOrDefault(move, 0L)) + wait;
    state.full.put(move, full);
    return Math.max(BETWEEN_CHARGES, full - now - wait);
  }

  /** The static charge of melee hits was spent on a move. */
  public static void staticSpent(ServerPlayer player, int charge) {
    if (charge >= FULL_STATIC && has(player, "lectro_overload")) state(player).overload = player.server.getTickCount() + OVERLOAD_TIME;
  }
}

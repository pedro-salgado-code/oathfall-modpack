package oathfall.fruits;

import com.google.gson.Gson;
import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.Arrays;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.function.Predicate;
import java.util.stream.Collectors;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.living.LivingDeathEvent;
import net.minecraftforge.event.entity.living.LivingHurtEvent;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.event.server.ServerStartingEvent;
import net.minecraftforge.event.server.ServerStoppedEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.registries.ForgeRegistries;
import net.puffish.skillsmod.api.Category;
import net.puffish.skillsmod.api.Skill;
import net.puffish.skillsmod.api.SkillsAPI;
import net.skill_tree_rpgs.utils.SkillHelper;
import spmovesets.spmovesets.movesets.Elementos.Vita.Ab1.GoblinData;
import spmovesets.spmovesets.movesets.FruitUtils;
import spmovesets.spmovesets.movesets.artifacts.CastContext;
import spmovesets.spmovesets.movesets.artifacts.SummonBond;
import spmovesets.spmovesets.movesets.cooldowns.CooldownManager;
import spmovesets.spmovesets.movesets.energy.EnergyManager;
import spmovesets.spmovesets.movesets.progression.FruitAbilityRegistry;
import spmovesets.spmovesets.movesets.progression.SyncAbilityProgressPacket;

/**
 * The trees of the fruits: one for each, and a player sees only that of the fruit they have. The trees, their texts and what every upgrade
 * does are in fruit_trees.py; the kinds of effects are carried out here, and changed numbers in Tuning. The first point goes to the fruit,
 * the next to Weapon and Body, and so on, and every two different bosses give the fruits one more. Every fruit's tree gets the same points, so changing fruit costs nothing and each tree is kept
 * as it was.
 */
public final class FruitTree {
  /**
   * What an upgrade does. It is for one move, or for all when that is 0.
   * HIT: hits are `by` stronger, only those from the methods in `within` and `when` something is so. WAIT and COST: times `by`; with `shift`,
   * only the move's Shift version. CHARGES: two uses, `only` for the wait of that name. SOONER, ENERGY, HEAL: each hit brings the move back
   * `by` seconds sooner, or gives `by` energy or health, up to `most` for each use. FOE: whom it hits gets an `effect`. AFTER: the player
   * gets one when the move starts. RAGE: after a hit, and STATIC: after 5 static charges, all moves hit `by` harder for `seconds`. KILL_...:
   * for each enemy defeated.
   */
  private enum Kind {
    HIT, WAIT, COST, CHARGES, SOONER(true), ENERGY(true), HEAL(true), FOE(true), AFTER, RAGE(true), STATIC, KILL_SOONER, KILL_HEAL;

    /** It gives something for every hit. HIT itself only changes how hard that is. */
    final boolean onHit;

    Kind() {
      this(false);
    }

    Kind(boolean onHit) {
      this.onHit = onHit;
    }
  }

  private record Effect(String upgrade, String kind, int move, double by, double most, String within, String when, Boolean shift, String only, String effect, int seconds, int level) {
    Kind type() {
      return Kind.valueOf(kind.toUpperCase(Locale.ROOT));
    }

    boolean isFor(int used) {
      return move == 0 || move == used;
    }

    boolean isFor(MoveHit hit) {
      return isFor(hit.move()) && (within == null || Arrays.stream(within.split(" ")).anyMatch(hit.within()::contains));
    }

    MobEffectInstance potion(boolean seen) {
      MobEffect potion = ForgeRegistries.MOB_EFFECTS.getValue(new ResourceLocation(effect));
      return new MobEffectInstance(potion, seconds * SECOND, level - 1, false, seen);
    }
  }

  private record Table(List<String> trees, List<Effect> effects) {}

  private static final Table TABLE = table();
  private static final ResourceLocation GENERAL = new ResourceLocation("skill_tree_rpgs", "weapon_skills"), SHARE = new ResourceLocation("oathfall_fruits", "share");

  private static final int SECOND = 20, FULL_STATIC = 5;
  /** A second use waits this long, so one press never spends both. */
  private static final long BETWEEN_CHARGES = 25;
  private static final double LOW_HEALTH = 0.5, HIGH_HEALTH = 0.8, FAR = 8;

  private static final class State {
    Set<String> upgrades = Set.of();
    List<Effect> effects = List.of();
    /** For a move with two charges: when both are back. */
    final Map<String, Long> full = new HashMap<>();
    /** What an effect with a limit has given since its move was last used. */
    final Map<Effect, Double> given = new HashMap<>();
    /** Until when all moves hit harder, by the effect that does it. */
    final Map<Effect, Integer> rage = new HashMap<>();
    /** The fruit, its moves and the bosses beaten since, as the player's screen last heard of them. */
    String progress = "";
  }

  /** The player's effects of a kind that count now. */
  private static List<Effect> effects(ServerPlayer player, Kind kind, Predicate<Effect> fits) {
    List<Effect> found = state(player).effects.stream().filter(effect -> effect.type() == kind && fits.test(effect)).toList();
    for (Effect effect : found) log(player, effect.upgrade, kind);
    return found;
  }

  private static final Map<UUID, State> STATES = new HashMap<>();

  private FruitTree() {}

  private static Table table() {
    try (var in = new InputStreamReader(FruitTree.class.getResourceAsStream("/oathfall_fruits/fruit_trees.json"), StandardCharsets.UTF_8)) {
      Table table = new Gson().fromJson(in, Table.class);
      table.effects.forEach(Effect::type);   // a kind we don't know stops the start
      return table;
    } catch (IOException e) {
      throw new IllegalStateException(e);
    }
  }

  static void register() {
    SkillsAPI.registerSkillUnlockEvent((player, category, skill) -> read(player));
    SkillsAPI.registerSkillLockEvent((player, category, skill) -> read(player));
    MinecraftForge.EVENT_BUS.addListener((TickEvent.PlayerTickEvent event) -> {
      if (event.phase == TickEvent.Phase.END && event.player instanceof ServerPlayer player && player.tickCount % SECOND == 0) share(player);
    });
    MinecraftForge.EVENT_BUS.addListener((PlayerEvent.PlayerLoggedOutEvent event) -> STATES.remove(event.getEntity().getUUID()));
    MinecraftForge.EVENT_BUS.addListener((ServerStartingEvent event) -> {   // the Orb of Oblivion gives these points back too
      for (String fruit : TABLE.trees) if (!SkillHelper.RESET_CATEGORIES.contains(id(fruit))) SkillHelper.RESET_CATEGORIES.add(id(fruit));
    });
    MinecraftForge.EVENT_BUS.addListener(EventPriority.HIGH, FruitTree::summonHit);
    MinecraftForge.EVENT_BUS.addListener(EventPriority.LOWEST, FruitTree::kill);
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
    return fruit == null ? "" : fruit.toLowerCase(Locale.ROOT);
  }

  private static void read(ServerPlayer player) {
    String fruit = fruit(player);
    Category tree = TABLE.trees.contains(fruit) ? SkillsAPI.getCategory(id(fruit)).orElse(null) : null;
    State state = state(player);
    Set<String> upgrades = tree == null || !tree.isUnlocked(player) ? Set.of() : tree.streamUnlockedSkills(player).map(Skill::getId).collect(Collectors.toSet());
    if (upgrades.equals(state.upgrades)) return;
    state.upgrades = upgrades;
    state.effects = TABLE.effects.stream().filter(effect -> upgrades.contains(effect.upgrade)).toList();
  }

  /** Shows the tree of the player's fruit and shares out the points. Weapon and Body is where they are earned. */
  private static void share(ServerPlayer player) {
    Category general = SkillsAPI.getCategory(GENERAL).orElse(null);
    if (general == null) return;
    String fruit = fruit(player);
    int earned = general.getPointsTotal(player) - general.getPoints(player, SHARE), forFruit = (earned + 1) / 2, withBosses = forFruit + Growth.points(player);
    if (general.getPoints(player, SHARE) != -forFruit) general.setPointsSilently(player, SHARE, -forFruit);
    for (String name : TABLE.trees) SkillsAPI.getCategory(id(name)).ifPresent(tree -> {
      if (tree.getPoints(player, SHARE) != withBosses) tree.setPointsSilently(player, SHARE, withBosses);
      boolean own = name.equals(fruit);
      if (own && !tree.isUnlocked(player)) tree.unlock(player);
      if (!own && tree.isUnlocked(player)) tree.lock(player);
      if (own) showMoves(player, tree, name);
    });
    read(player);
    String progress = fruit + Growth.moves(player) + " " + Growth.towardsNextMove(player);
    if (progress.equals(state(player).progress)) return;
    state(player).progress = progress;
    SyncAbilityProgressPacket.sendTo(player, false);
  }

  /** The passive and the earned moves are in the tree without points, and the other moves wait there. */
  private static void showMoves(ServerPlayer player, Category tree, String fruit) {
    Set<String> has = tree.streamUnlockedSkills(player).map(Skill::getId).collect(Collectors.toSet());
    int earned = Growth.moves(player);
    show(player, tree, has, fruit + "_seed", true);
    for (int move = 1; move <= FruitAbilityRegistry.maxTier(fruit); move++) show(player, tree, has, fruit + "_move_" + move, move <= earned);
  }

  private static void show(ServerPlayer player, Category tree, Set<String> has, String id, boolean shown) {
    if (has.contains(id) == shown) return;
    Skill skill = tree.getSkill(id).orElseThrow();
    if (shown) skill.unlock(player); else skill.lock(player);
  }

  private static boolean has(Object who, String upgrade, Number better) {
    ServerPlayer player = MoveHit.owner(who);
    boolean has = player != null && state(player).upgrades.contains(upgrade);
    if (has) log(player, upgrade, better);
    return has;
  }

  private static void log(ServerPlayer player, String upgrade, Object what) {
    if (OathfallFruits.settings().logHits) OathfallFruits.LOG.info("{} uses {}: {}", player.getScoreboardName(), upgrade, what);
  }

  /** A number in the mod's code (see Tuning): the better one if the player it works for has the upgrade. */
  public static int tuned(int number, Object who, String upgrade, int better) {
    return has(who, upgrade, better) ? better : number;
  }

  public static long tuned(long number, Object who, String upgrade, long better) {
    return has(who, upgrade, better) ? better : number;
  }

  public static float tuned(float number, Object who, String upgrade, float better) {
    return has(who, upgrade, better) ? better : number;
  }

  public static double tuned(double number, Object who, String upgrade, double better) {
    return has(who, upgrade, better) ? better : number;
  }

  /** What the tree adds to a hit of a move, as a share of it. What a hit gives the player is given here too. */
  static double hit(ServerPlayer player, LivingEntity target, MoveHit hit, boolean summon) {
    State state = state(player);
    int now = player.server.getTickCount();
    double more = 0;
    for (Effect effect : effects(player, Kind.HIT, effect -> effect.isFor(hit) && holds(effect.when, player, target, summon))) more += effect.by;
    for (Map.Entry<Effect, Integer> rage : state.rage.entrySet()) if (rage.getValue() > now) more += rage.getKey().by;
    for (Effect effect : state.effects) {
      if (!effect.isFor(hit) || !effect.type().onHit) continue;
      log(player, effect.upgrade, effect.type());
      switch (effect.type()) {
        case SOONER -> sooner(player, state, effect.move, Math.round(give(state, effect) * SECOND));
        case ENERGY -> EnergyManager.addEnergy(player, (float) give(state, effect));
        case HEAL -> player.heal((float) give(state, effect));
        case FOE -> target.addEffect(effect.potion(true), player);
        case RAGE -> state.rage.put(effect, now + effect.seconds * SECOND);
        default -> {}
      }
    }
    if (OathfallFruits.settings().logHits) OathfallFruits.LOG.info("{} tree adds {} to move {} {}", player.getScoreboardName(), more, hit.move(), hit.within());
    return more;
  }

  private static boolean holds(String when, ServerPlayer player, LivingEntity target, boolean summon) {
    if (when == null) return true;
    float mine = player.getHealth() / player.getMaxHealth();
    return switch (when) {
      case "low" -> target.getHealth() < target.getMaxHealth() * LOW_HEALTH;
      case "hurt" -> mine < LOW_HEALTH;
      case "healthy" -> mine > HIGH_HEALTH;
      case "burning" -> target.isOnFire();
      case "frozen" -> target.getTicksFrozen() > 0;
      case "slowed" -> target.hasEffect(MobEffects.MOVEMENT_SLOWDOWN);
      case "airborne" -> !target.onGround() && !target.isInWater();
      case "far" -> target.distanceTo(player) > FAR;
      case "summon" -> summon;
      case "hunted" -> hunted(player, target);
      default -> throw new IllegalArgumentException(when);
    };
  }

  private static boolean hunted(ServerPlayer player, LivingEntity target) {
    GoblinData.State goblin = GoblinData.get(player.getUUID());
    return goblin != null && target.getUUID().equals(goblin.followTarget);
  }

  /** How much a hit still gives, up to the limit for each use of the move. */
  private static double give(State state, Effect effect) {
    double given = state.given.getOrDefault(effect, 0.0), now = Math.min(effect.by, effect.most - given);
    state.given.put(effect, given + now);
    return now;
  }

  /** The hits of summons that fight by themselves are not in the player's name, so OathfallFruits.scale doesn't see them. */
  private static void summonHit(LivingHurtEvent event) {
    ServerPlayer owner = summoner(event.getSource());
    if (owner == null || event.getEntity() == owner) return;
    event.setAmount((float) (event.getAmount() * (1 + hit(owner, event.getEntity(), MoveHit.ofSummon(event.getSource()), true))));
  }

  private static ServerPlayer summoner(DamageSource source) {
    return source.getEntity() instanceof ServerPlayer ? null : SummonBond.ownerOf(source.getEntity());
  }

  private static void kill(LivingDeathEvent event) {
    ServerPlayer player = event.getSource().getEntity() instanceof ServerPlayer self ? self : summoner(event.getSource());
    if (player == null || event.getEntity() == player) return;
    State state = state(player);
    for (Effect effect : effects(player, Kind.KILL_HEAL, effect -> true)) player.heal((float) effect.by);
    for (Effect effect : effects(player, Kind.KILL_SOONER, effect -> true)) {
      long ticks = Math.round(effect.by * SECOND);
      state.full.replaceAll((name, full) -> full - ticks);
      CooldownManager.reduceAll(player, ticks);
    }
  }

  private static void sooner(ServerPlayer player, State state, int move, long ticks) {
    if (ticks <= 0) return;
    for (String name : Growth.waitsOf(fruit(player), move)) {
      state.full.computeIfPresent(name, (same, full) -> full - ticks);
      CooldownManager.shorten(player, name, ticks);
    }
  }

  /** The key that is being pressed right now, 0 for none. The last move of a fruit takes its energy a little later. */
  private static int pressed(ServerPlayer player) {
    CastContext.Press press = CastContext.current(player);
    return press == null ? 0 : press.slot;
  }

  /** A move started and its energy is paid. */
  static void moveStarted(ServerPlayer player) {
    State state = state(player);
    int move = pressed(player);
    state.given.keySet().removeIf(effect -> effect.move == move);
    for (Effect effect : effects(player, Kind.AFTER, effect -> effect.isFor(move))) player.addEffect(effect.potion(false));
  }

  public static double cost(ServerPlayer player) {
    int move = pressed(player);
    return effects(player, Kind.COST, effect -> effect.isFor(move)).stream().mapToDouble(Effect::by).reduce(1, (a, b) -> a * b);
  }

  /** How long the player waits for a move, after everything else that changes it. */
  public static long wait(ServerPlayer player, String name, long now, long wait) {
    long changed = changed(player, name, now, wait);
    if (OathfallFruits.settings().logHits) OathfallFruits.LOG.info("{} waits {} ticks for {}, {} without the tree", player.getScoreboardName(), changed, name, wait);
    return changed;
  }

  private static long changed(ServerPlayer player, String name, long now, long wait) {
    State state = state(player);
    int move = Growth.moveOf(name);
    state.given.keySet().removeIf(effect -> effect.move == move);
    if (wait <= 0 || state.effects.isEmpty()) return wait;
    for (Effect effect : effects(player, Kind.WAIT, effect -> effect.isFor(move) && (effect.shift == null || player.isShiftKeyDown()))) wait = Math.round(wait * effect.by);
    if (effects(player, Kind.CHARGES, effect -> effect.move == move && (effect.only == null || effect.only.equals(name))).isEmpty()) return wait;
    long full = Math.max(now, state.full.getOrDefault(name, 0L)) + wait;
    state.full.put(name, full);
    return Math.max(BETWEEN_CHARGES, full - now - wait);
  }

  /** The static charge of Lectro's melee hits was spent on a move. */
  public static void staticSpent(ServerPlayer player, int charge) {
    if (charge < FULL_STATIC) return;
    State state = state(player);
    for (Effect effect : effects(player, Kind.STATIC, effect -> true)) state.rage.put(effect, player.server.getTickCount() + effect.seconds * SECOND);
  }
}

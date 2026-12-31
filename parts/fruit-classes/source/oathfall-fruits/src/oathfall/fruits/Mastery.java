package oathfall.fruits;

import java.util.EnumMap;
import java.util.HashMap;
import java.util.Locale;
import java.util.Map;
import java.util.UUID;
import net.blay09.mods.hardcorerevival.HardcoreRevival;
import net.minecraft.ChatFormatting;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageTypes;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.RangedAttribute;
import net.minecraft.world.entity.player.Player;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.entity.EntityAttributeModificationEvent;
import net.minecraftforge.event.entity.living.LivingDamageEvent;
import net.minecraftforge.event.entity.living.LivingDeathEvent;
import net.minecraftforge.event.entity.living.LivingHurtEvent;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.event.server.ServerStoppedEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;
import spmovesets.spmovesets.movesets.energy.EnergyManager;

/**
 * The talents of the Fruit Mastery tree. The tree itself, its texts and how strong each talent is are in mastery.py: a talent there
 * raises the attribute of the same name here from 0. The times and limits below are said in those texts too.
 */
public final class Mastery {
  enum Talent {
    ENERGY_SAVED, OPENING_BLOW, FINISHING_BLOW, FULL_CHARGE, KILL_ENERGY, MOVE_ENERGY, STORM,
    STRIKE_ENERGY, SPELLBLADE, BLADE_DANCE, MARK, SHOT_ENERGY, LONG_SHOT,
    LAST_STAND, IRON_WILL, UNDYING, SLIPSTREAM, RIPOSTE, GHOST_STEP;

    private final RegistryObject<Attribute> attribute;

    Talent() {
      String id = name().toLowerCase(Locale.ROOT);
      attribute = REGISTER.register(id, () -> new RangedAttribute("attribute.oathfall_fruits." + id, 0, 0, 100));
    }

    double of(Player player) {
      return player.getAttributeValue(attribute.get());
    }
  }

  private static final DeferredRegister<Attribute> REGISTER = DeferredRegister.create(ForgeRegistries.ATTRIBUTES, "oathfall_fruits");

  private static final int SECOND = 20;
  private static final double OPENING_HEALTH = 0.8, FINISHING_HEALTH = 0.35, LAST_STAND_HEALTH = 0.35, UNDYING_HEALTH = 0.25;
  private static final float FULL_ENERGY = 95;
  private static final int FULL_CHARGE_TIME = 4 * SECOND, STORM_TIME = 6 * SECOND, DANCE_TIME = 4 * SECOND, SPELLBLADE_TIME = 5 * SECOND,
      MARK_TIME = 6 * SECOND, RIPOSTE_TIME = 3 * SECOND, GHOST_TIME = 2 * SECOND, ENERGY_WAIT = SECOND / 2, UNDYING_WAIT = 300 * SECOND;
  private static final int MOST_STACKS = 5;
  private static final double LONG_SHOT_DISTANCE = 12;
  private static final String UNDYING_READY = "oathfall_undying_ready";

  /** What a player did in the last seconds. Times are server ticks, and each says when something ends. */
  private static final class Recent {
    int fullCharge, storm, stormStacks, danced, spellblade, riposte, ghost;
    int danceStacks, dancedStacks;
    UUID marked;
    int mark;
    final Map<Talent, Integer> energyAgain = new EnumMap<>(Talent.class);
  }

  private static final Map<UUID, Recent> RECENT = new HashMap<>();

  private Mastery() {}

  static void register(IEventBus bus) {
    Talent.values();   // each registers its attribute
    REGISTER.register(bus);
    bus.addListener((EntityAttributeModificationEvent event) -> {
      for (Talent talent : Talent.values()) event.add(EntityType.PLAYER, talent.attribute.get());
    });
    MinecraftForge.EVENT_BUS.addListener(EventPriority.HIGH, Mastery::weaponHit);
    MinecraftForge.EVENT_BUS.addListener(EventPriority.HIGH, Mastery::playerHurt);
    MinecraftForge.EVENT_BUS.addListener(EventPriority.LOWEST, Mastery::undying);
    MinecraftForge.EVENT_BUS.addListener(EventPriority.LOWEST, Mastery::kill);
    MinecraftForge.EVENT_BUS.addListener((PlayerEvent.PlayerLoggedOutEvent event) -> RECENT.remove(event.getEntity().getUUID()));
    MinecraftForge.EVENT_BUS.addListener((ServerStoppedEvent event) -> RECENT.clear());
  }

  private static Recent recent(Player player) {
    return RECENT.computeIfAbsent(player.getUUID(), id -> new Recent());
  }

  private static int now(ServerPlayer player) {
    return player.server.getTickCount();
  }

  public static float cost(ServerPlayer player, float energy) {
    return (float) (energy * Math.max(0, 1 - Talent.ENERGY_SAVED.of(player)) * FruitTree.cost(player));
  }

  /** A move started and its energy is paid. */
  public static void moveStarted(ServerPlayer player, float energyBefore) {
    FruitTree.moveStarted(player);
    Recent recent = recent(player);
    int now = now(player);
    if (energyBefore >= FULL_ENERGY) recent.fullCharge = now + FULL_CHARGE_TIME;
    recent.stormStacks = recent.storm > now ? Math.min(MOST_STACKS, recent.stormStacks + 1) : 1;
    recent.storm = now + STORM_TIME;
    recent.spellblade = now + SPELLBLADE_TIME;
    if (recent.danceStacks > 0) {
      recent.dancedStacks = recent.danceStacks;
      recent.danced = now + DANCE_TIME;
      recent.danceStacks = 0;
    }
  }

  /** What the talents multiply the hit of a move by. */
  static double moveHit(ServerPlayer player, LivingEntity target) {
    Recent recent = recent(player);
    int now = now(player);
    double health = target.getHealth() / target.getMaxHealth(), more = 1 + FruitTree.hit(player);
    if (health > OPENING_HEALTH) more += Talent.OPENING_BLOW.of(player);
    if (health < FINISHING_HEALTH) more += Talent.FINISHING_BLOW.of(player);
    if (recent.fullCharge > now) more += Talent.FULL_CHARGE.of(player);
    if (recent.storm > now) more += Talent.STORM.of(player) * recent.stormStacks;
    if (recent.danced > now) more += Talent.BLADE_DANCE.of(player) * recent.dancedStacks;
    if (recent.mark > now && target.getUUID().equals(recent.marked)) more += Talent.MARK.of(player);
    if (recent.riposte > now) more += Talent.RIPOSTE.of(player);
    energy(player, recent, Talent.MOVE_ENERGY);
    return more;
  }

  private static void energy(ServerPlayer player, Recent recent, Talent talent) {
    double amount = talent.of(player);
    if (amount <= 0 || recent.energyAgain.getOrDefault(talent, 0) > now(player)) return;
    recent.energyAgain.put(talent, now(player) + ENERGY_WAIT);
    EnergyManager.addEnergy(player, (float) amount);
  }

  private static void weaponHit(LivingHurtEvent event) {
    DamageSource source = event.getSource();
    LivingEntity target = event.getEntity();
    if (!(source.getEntity() instanceof ServerPlayer player) || target == player || OathfallFruits.fromFruit(source)) return;
    Recent recent = recent(player);
    int now = now(player);
    double more = 1;
    if (source.is(DamageTypeTags.IS_PROJECTILE)) {
      if (player.distanceTo(target) > LONG_SHOT_DISTANCE) more += Talent.LONG_SHOT.of(player);
      recent.marked = target.getUUID();
      recent.mark = now + MARK_TIME;
      energy(player, recent, Talent.SHOT_ENERGY);
    } else if (source.is(DamageTypes.PLAYER_ATTACK)) {
      if (recent.spellblade > now) {
        more += Talent.SPELLBLADE.of(player);
        recent.spellblade = 0;
      }
      recent.danceStacks = Math.min(MOST_STACKS, recent.danceStacks + 1);
      energy(player, recent, Talent.STRIKE_ENERGY);
    } else return;
    if (recent.riposte > now) more += Talent.RIPOSTE.of(player);
    if (OathfallFruits.settings().logHits) OathfallFruits.LOG.info("{} weapon on {}: {} x {}", player.getScoreboardName(), target.getType(), event.getAmount(), more);
    event.setAmount((float) (event.getAmount() * more));
  }

  private static void playerHurt(LivingHurtEvent event) {
    if (!(event.getEntity() instanceof ServerPlayer player) || event.getSource().is(DamageTypeTags.BYPASSES_INVULNERABILITY)) return;
    double kept = 1;
    if (player.getHealth() < player.getMaxHealth() * LAST_STAND_HEALTH) kept *= 1 - Talent.LAST_STAND.of(player);
    if (EnergyManager.getOrCreate(player.getUUID()).isCharging) kept *= 1 - Talent.IRON_WILL.of(player);
    if (recent(player).ghost > now(player)) kept *= 1 - Talent.GHOST_STEP.of(player);
    event.setAmount((float) (event.getAmount() * Math.max(0, kept)));
  }

  /** After armor and absorption, so the damage is what the player really loses. */
  private static void undying(LivingDamageEvent event) {
    if (!(event.getEntity() instanceof ServerPlayer player) || event.getAmount() < player.getHealth() || Talent.UNDYING.of(player) <= 0
        || event.getSource().is(DamageTypeTags.BYPASSES_INVULNERABILITY) || HardcoreRevival.getRevivalData(player).isKnockedOut()) return;
    long now = player.server.overworld().getGameTime();
    var data = player.getPersistentData();
    if (data.getLong(UNDYING_READY) > now) return;
    data.putLong(UNDYING_READY, now + UNDYING_WAIT);
    event.setAmount(0);
    player.setHealth((float) (player.getMaxHealth() * UNDYING_HEALTH));
    player.level().playSound(null, player.blockPosition(), SoundEvents.TOTEM_USE, SoundSource.PLAYERS, 0.7F, 1.2F);
    player.serverLevel().sendParticles(ParticleTypes.TOTEM_OF_UNDYING, player.getX(), player.getY() + 1, player.getZ(), 40, 0.4, 0.8, 0.4, 0.3);
    player.displayClientMessage(Component.translatable("oathfall_fruits.undying").withStyle(ChatFormatting.GOLD), true);
  }

  private static void kill(LivingDeathEvent event) {
    if (event.getSource().getEntity() instanceof ServerPlayer player && event.getEntity() != player)
      EnergyManager.addEnergy(player, (float) Talent.KILL_ENERGY.of(player));
  }

  static void dodged(ServerPlayer player) {
    Recent recent = recent(player);
    recent.riposte = now(player) + RIPOSTE_TIME;
    recent.ghost = now(player) + GHOST_TIME;
    EnergyManager.addEnergy(player, (float) Talent.SLIPSTREAM.of(player));
  }
}

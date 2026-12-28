package oathfall.enchants;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.EnumMap;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.WeakHashMap;
import net.bettercombat.api.AttackHand;
import net.bettercombat.api.EntityPlayer_BetterCombat;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageType;
import net.minecraft.world.damagesource.DamageTypes;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.NeutralMob;
import net.minecraft.world.entity.OwnableEntity;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.common.Tags;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.EntityJoinLevelEvent;
import net.minecraftforge.event.entity.living.LivingDamageEvent;
import net.minecraftforge.event.entity.living.LivingDeathEvent;
import net.minecraftforge.event.entity.living.LivingEvent;
import net.minecraftforge.event.entity.living.LivingHurtEvent;
import net.minecraftforge.event.entity.living.LivingKnockBackEvent;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.event.server.ServerStoppedEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.util.ObfuscationReflectionHelper;
import net.minecraftforge.registries.ForgeRegistries;

/** What the powers do. Everything runs on the server thread. */
public final class Fights {
  private static final String SHOT_WITH = "oathfall_power";
  private static final ResourceKey<DamageType> LIGHTNING = damageType("chain_lightning"), FROST = damageType("shatter"), SOUL = damageType("spirit"), EMBER = damageType("ember");
  private static final UUID RHYTHM_ID = UUID.fromString("6a1c8a0e-5f1d-4b58-9f0c-0a7f0c1d2e3f");
  private static final List<ResourceLocation> SPEEDS = List.of(new ResourceLocation("minecraft:generic.attack_speed"), new ResourceLocation("spell_power:haste"), new ResourceLocation("ranged_weapon:haste"));
  private static final java.lang.reflect.Field LAST_HURT = ObfuscationReflectionHelper.findField(LivingEntity.class, "f_20898_");

  private static final class Fighter {
    final Map<Power, Long> readyAt = new EnumMap<>(Power.class);
    int steps, pullHits;
    long rhythmEnds, lastStep = -1, lastPullHit = -1;
    float usualHit = 3;
  }

  private static final class Cold {
    int hits;
    long lastHit, frozenUntil, immuneUntil;
  }

  private record Later(long at, Runnable what) {}

  private static final class Trail {
    final Player owner;
    final ServerLevel level;
    final float damage;
    final List<Vec3> flames = new ArrayList<>();
    final Map<LivingEntity, Long> burned = new HashMap<>();
    final long start;

    Trail(Player owner, ServerLevel level, float damage, long start) {
      this.owner = owner;
      this.level = level;
      this.damage = damage;
      this.start = start;
    }
  }

  private static final Map<UUID, Fighter> FIGHTERS = new HashMap<>();
  private static final Map<LivingEntity, Cold> COLD = new WeakHashMap<>();
  private static final List<Later> LATER = new ArrayList<>();
  private static final List<Trail> TRAILS = new ArrayList<>();
  private static long now;
  /** True while a power itself deals damage, so that powers never set off each other. */
  private static boolean dealing;
  /** How many spirits led to the kill that is happening now. */
  private static int spirits;

  // Who may be hurt

  /** Something that fights players. Pets, villagers and calm creatures are never drawn into a fight. */
  private static boolean isFoe(LivingEntity e, Player player) {
    if (!(e instanceof Mob mob) || !e.isAlive() || e.isAlliedTo(player) || (e instanceof OwnableEntity pet && pet.getOwnerUUID() != null)) return false;
    LivingEntity target = mob.getTarget();
    if (target instanceof Player || (target instanceof OwnableEntity pet && pet.getOwner() instanceof Player)) return true;
    return target == null && e.getType().getCategory() == MobCategory.MONSTER && !(e instanceof NeutralMob)
        && ForgeRegistries.ENTITY_TYPES.getKey(e.getType()).getNamespace().equals("minecraft");
  }

  /** The enemy that a player hits on purpose. It may not have noticed the player yet. */
  private static boolean isStruckFoe(LivingEntity e, Player player) {
    return isFoe(e, player) || (e instanceof Enemy && !(e instanceof OwnableEntity pet && pet.getOwnerUUID() != null) && !e.isAlliedTo(player));
  }

  private static boolean isBig(LivingEntity e) {
    return e.getMaxHealth() >= Numbers.BIG_HEALTH.get() || e.getType().is(Tags.EntityTypes.BOSSES);
  }

  private static List<LivingEntity> foesNear(ServerLevel level, Vec3 at, double range, Player player, LivingEntity except) {
    return level.getEntitiesOfClass(LivingEntity.class, new AABB(at, at).inflate(range), e -> e != except && isFoe(e, player) && middle(e).distanceTo(at) <= range + e.getBbWidth() / 2);
  }

  // Hits

  @SubscribeEvent
  public static void onShot(EntityJoinLevelEvent event) {
    if (event.getLevel().isClientSide() || event.loadedFromDisk() || !(event.getEntity() instanceof Projectile shot) || !(shot.getOwner() instanceof Player player)) return;
    Power power = OathfallEnchants.weaponPower(player.isUsingItem() ? player.getUseItem() : player.getMainHandItem());
    if (power != null) shot.getPersistentData().putString(SHOT_WITH, power.name());
  }

  private static Power powerOf(DamageSource source, Player player) {
    Entity direct = source.getDirectEntity();
    if (direct == null || direct == player) {
      // During a Better Combat swing this is the weapon that swings, which can be the second one
      AttackHand swing = ((EntityPlayer_BetterCombat) player).getCurrentAttack();
      return OathfallEnchants.weaponPower(swing != null ? swing.itemStack() : player.getMainHandItem());
    }
    String shotWith = direct.getPersistentData().getString(SHOT_WITH);
    return shotWith.isEmpty() ? null : Power.valueOf(shotWith);
  }

  @SubscribeEvent(priority = EventPriority.LOWEST)
  public static void onHit(LivingHurtEvent event) {
    LivingEntity foe = event.getEntity();
    if (dealing || event.getAmount() <= 0 || !(foe.level() instanceof ServerLevel level) || !(event.getSource().getEntity() instanceof Player player)) return;
    if (event.getSource().is(DamageTypes.THORNS) || !player.isAlive() || !isStruckFoe(foe, player)) return;
    Fighter fighter = fighter(player);
    fighter.usualHit = fighter.usualHit * 0.7F + event.getAmount() * 0.3F;
    Power power = powerOf(event.getSource(), player);
    if (power == null) return;
    switch (power) {
      case CHAIN_LIGHTNING -> {
        if (ready(fighter, power)) chainLightning(level, player, foe, event.getAmount(), fighter);
      }
      case FROSTBITE -> chill(level, foe, event);
      case BATTLE_RHYTHM -> step(player, fighter);
      case MAELSTROM -> pull(level, player, foe, fighter);
      case LIFESTEAL -> {
        if (!ready(fighter, power) || player.getHealth() >= player.getMaxHealth()) return;
        wait(fighter, power, isBig(foe) ? Numbers.LEECH_WAIT_BIG.get() : Numbers.LEECH_WAIT.get());
        player.heal(Numbers.LEECH_HEAL.get().floatValue());
        line(level, ParticleTypes.DAMAGE_INDICATOR, middle(foe), middle(player), 0.5);
        level.sendParticles(ParticleTypes.HEART, player.getX(), player.getY() + 1.6, player.getZ(), 2, 0.3, 0.2, 0.3, 0);
      }
      default -> {}   // Restless Souls waits for a kill
    }
  }

  private static void chainLightning(ServerLevel level, Player player, LivingEntity struck, float hit, Fighter fighter) {
    if (foesNear(level, middle(struck), 5, player, struck).isEmpty()) return;
    wait(fighter, Power.CHAIN_LIGHTNING, Numbers.CHAIN_WAIT.get());
    Set<LivingEntity> done = new HashSet<>(Set.of(struck));
    jump(level, player, middle(struck), hit, Numbers.CHAIN_FIRST.get(), Numbers.CHAIN_JUMPS.get(), done);
  }

  private static void jump(ServerLevel level, Player player, Vec3 from, float hit, double share, int left, Set<LivingEntity> done) {
    if (left == 0 || share <= 0) return;
    LivingEntity next = foesNear(level, from, 5, player, null).stream().filter(e -> !done.contains(e)).min(Comparator.comparingDouble(e -> middle(e).distanceToSqr(from))).orElse(null);
    if (next == null) return;
    done.add(next);
    Vec3 to = middle(next);
    later(3, () -> {
      Vec3 half = from.add(to).scale(0.5).add(level.random.nextGaussian() * 0.35, level.random.nextGaussian() * 0.35, level.random.nextGaussian() * 0.35);
      line(level, ParticleTypes.ELECTRIC_SPARK, from, half, 0.06);
      line(level, ParticleTypes.ELECTRIC_SPARK, half, to, 0.06);
      level.sendParticles(ParticleTypes.ELECTRIC_SPARK, to.x, to.y, to.z, 14, next.getBbWidth() / 2, next.getBbHeight() / 4, next.getBbWidth() / 2, 0.3);
      sound(level, to, SoundEvents.AMETHYST_BLOCK_HIT, 1.2F, 1.8F);
      sound(level, to, SoundEvents.FIREWORK_ROCKET_TWINKLE, 0.5F, 2);
      deal(level, player, next, (float) (hit * share), LIGHTNING);
      jump(level, player, to, hit, share - Numbers.CHAIN_LOSS.get(), left - 1, done);
    });
  }

  private static void chill(ServerLevel level, LivingEntity foe, LivingHurtEvent event) {
    Cold cold = COLD.computeIfAbsent(foe, e -> new Cold());
    if (now < cold.immuneUntil) return;
    if (now - cold.lastHit > 120) cold.hits = 0;
    cold.lastHit = now;
    Vec3 at = middle(foe);
    level.sendParticles(ParticleTypes.SNOWFLAKE, at.x, at.y, at.z, 4 + 4 * cold.hits, foe.getBbWidth() / 2, foe.getBbHeight() / 3, foe.getBbWidth() / 2, 0.02);
    if (++cold.hits < Numbers.FROST_HITS.get()) return;
    cold.hits = 0;
    ice(level, foe, 25);
    if (isBig(foe)) {
      event.setAmount((float) (event.getAmount() * (1 + Numbers.FROST_BIG_BONUS.get())));
      return;
    }
    cold.frozenUntil = now + Numbers.FROST_TIME.get();
    foe.setTicksFrozen(foe.getTicksRequiredToFreeze() + 1);   // makes it shiver; the game's own cold damage waits while it can't act
    cold.immuneUntil = now + Numbers.FROST_WAIT.get();
    sound(level, at, SoundEvents.PLAYER_HURT_FREEZE, 1, 0.8F);
  }

  /** A frozen enemy does nothing at all. The clocks that make it red and safe after a hit must go on, or it could not be hit. */
  @SubscribeEvent
  public static void onFoeTick(LivingEvent.LivingTickEvent event) {
    LivingEntity foe = event.getEntity();
    if (COLD.isEmpty() || foe.level().isClientSide() || foe.isDeadOrDying()) return;
    Cold cold = COLD.get(foe);
    if (cold == null || cold.frozenUntil == 0) return;
    if (now >= cold.frozenUntil) {
      cold.frozenUntil = 0;
      foe.setTicksFrozen(0);
      return;
    }
    event.setCanceled(true);
    if (foe.invulnerableTime > 0) foe.invulnerableTime--;
    if (foe.hurtTime > 0) foe.hurtTime--;
    if (foe.level() instanceof ServerLevel level && now % 4 == 0) ice(level, foe, 10);
  }

  private static void step(Player player, Fighter fighter) {
    if (now - fighter.lastStep >= 8 && fighter.steps < Numbers.RHYTHM_STEPS.get()) {
      fighter.lastStep = now;
      setSteps(player, fighter, fighter.steps + 1);
      sound((ServerLevel) player.level(), player.position(), SoundEvents.NOTE_BLOCK_BASEDRUM.value(), 0.5F, 0.8F + 0.15F * fighter.steps);
    }
    fighter.rhythmEnds = now + Numbers.RHYTHM_TIME.get();
  }

  private static void setSteps(Player player, Fighter fighter, int steps) {
    fighter.steps = steps;
    for (ResourceLocation id : SPEEDS) {
      Attribute attribute = ForgeRegistries.ATTRIBUTES.getValue(id);
      AttributeInstance speed = attribute == null ? null : player.getAttribute(attribute);
      if (speed == null) continue;
      speed.removeModifier(RHYTHM_ID);
      if (steps > 0) speed.addTransientModifier(new AttributeModifier(RHYTHM_ID, "Battle Rhythm", steps * Numbers.RHYTHM_STEP.get(), AttributeModifier.Operation.MULTIPLY_TOTAL));
    }
  }

  private static void pull(ServerLevel level, Player player, LivingEntity foe, Fighter fighter) {
    if (fighter.lastPullHit == now) return;   // one swing through a crowd counts once
    fighter.lastPullHit = now;
    if (++fighter.pullHits < Numbers.PULL_HITS.get() || !ready(fighter, Power.MAELSTROM)) return;
    List<LivingEntity> others = foesNear(level, middle(foe), 6, player, foe);
    others.removeIf(Fights::isBig);
    if (others.isEmpty()) return;
    fighter.pullHits = 0;
    wait(fighter, Power.MAELSTROM, Numbers.PULL_WAIT.get());
    Vec3 center = foe.position();
    for (LivingEntity e : others) {
      Vec3 way = center.subtract(e.position());
      Vec3 push = way.normalize().scale(Math.min(way.length() * 0.22, 1.1));
      e.setDeltaMovement(push.x, 0.25, push.z);
      e.hurtMarked = true;
    }
    for (int i = 0; i < 40; i++) {
      double a = i * 0.47, r = 4.5 - i * 0.1;
      Vec3 p = center.add(Math.cos(a) * r, 0.3 + i * 0.03, Math.sin(a) * r);
      level.sendParticles(ParticleTypes.CLOUD, p.x, p.y, p.z, 0, -Math.cos(a), 0, -Math.sin(a), 0.25);
    }
    sound(level, center, SoundEvents.ENDER_DRAGON_FLAP, 0.8F, 0.7F);
  }

  // Kills

  @SubscribeEvent(priority = EventPriority.LOWEST)
  public static void onDeath(LivingDeathEvent event) {
    LivingEntity dead = event.getEntity();
    if (!(dead.level() instanceof ServerLevel level) || !(event.getSource().getEntity() instanceof Player player) || !isStruckFoe(dead, player)) return;
    float hit = fighter(player).usualHit;
    Cold cold = COLD.remove(dead);
    if (cold != null && now < cold.frozenUntil) {
      ice(level, dead, 60);
      sound(level, middle(dead), SoundEvents.GLASS_BREAK, 1, 0.8F);
      later(2, () -> foesNear(level, middle(dead), 3, player, dead).forEach(e -> deal(level, player, e, (float) (hit * Numbers.FROST_SHATTER.get()), FROST)));
    }
    boolean bySpirit = event.getSource().is(SOUL);
    if (dealing ? !bySpirit : powerOf(event.getSource(), player) != Power.RESTLESS_SOULS) return;
    int row = bySpirit ? spirits + 1 : 1;
    if (row <= Numbers.SOUL_KILLS.get()) sendSpirit(level, player, middle(dead), hit, row);
  }

  private static void sendSpirit(ServerLevel level, Player player, Vec3 from, float hit, int row) {
    LivingEntity foe = foesNear(level, from, 10, player, null).stream().min(Comparator.comparingDouble(e -> middle(e).distanceToSqr(from))).orElse(null);
    if (foe == null) return;
    sound(level, from, SoundEvents.SOUL_ESCAPE, 2, 1);
    int flight = 12;
    for (int i = 0; i <= flight; i++) {
      double t = i / (double) flight;
      later(i + 1, () -> {
        Vec3 p = from.lerp(middle(foe), t).add(0, Math.sin(t * Math.PI) * 1.2, 0);
        level.sendParticles(ParticleTypes.SOUL_FIRE_FLAME, p.x, p.y, p.z, 5, 0.08, 0.08, 0.08, 0.01);
        level.sendParticles(ParticleTypes.SOUL, p.x, p.y, p.z, 1, 0.05, 0.05, 0.05, 0.01);
        if (t < 1 || !foe.isAlive()) return;
        spirits = row;
        deal(level, player, foe, (float) (hit * Math.pow(Numbers.SOUL_SHARE.get(), row)), SOUL);
        spirits = 0;
      });
    }
  }

  // Armor

  static void rolled(Player player) {
    if (!(player.level() instanceof ServerLevel level) || !OathfallEnchants.has(player.getItemBySlot(EquipmentSlot.FEET), Power.EMBER_STEP)) return;
    Trail trail = new Trail(player, level, (float) (fighter(player).usualHit * Numbers.EMBER_SHARE.get()), now);
    TRAILS.add(trail);
    for (int i = 0; i <= 10; i += 2) later(i, () -> trail.flames.add(player.position()));
    sound(level, player.position(), SoundEvents.FIRECHARGE_USE, 0.5F, 1.4F);
  }

  private static void burn(Trail trail) {
    long age = now - trail.start;
    if (age % 4 == 0) trail.flames.forEach(p -> trail.level.sendParticles(ParticleTypes.FLAME, p.x, p.y + 0.1, p.z, 3, 0.25, 0.05, 0.25, 0.01));
    if (age % 5 != 0) return;
    for (Vec3 p : trail.flames) {
      for (LivingEntity e : trail.level.getEntitiesOfClass(LivingEntity.class, new AABB(p, p).inflate(1.2, 1, 1.2), e -> isFoe(e, trail.owner))) {
        if (now - trail.burned.getOrDefault(e, -20L) < 20) continue;
        trail.burned.put(e, now);
        deal(trail.level, trail.owner, e, trail.damage, EMBER);
      }
    }
  }

  @SubscribeEvent(priority = EventPriority.LOWEST)
  public static void onPlayerDamage(LivingDamageEvent event) {
    if (!(event.getEntity() instanceof Player player) || !(player.level() instanceof ServerLevel level) || event.getAmount() <= 0) return;
    Fighter fighter = fighter(player);
    if (fighter.steps > 0 && event.getSource().getEntity() != null) setSteps(player, fighter, 0);
    float left = player.getHealth() - event.getAmount();
    if (left <= 0 || left > player.getMaxHealth() * Numbers.STAND_BELOW.get()) return;
    if (!ready(fighter, Power.LAST_STAND) || !OathfallEnchants.has(player.getItemBySlot(EquipmentSlot.CHEST), Power.LAST_STAND)) return;
    wait(fighter, Power.LAST_STAND, Numbers.STAND_WAIT.get());
    later(1, () -> {
      if (!player.isAlive()) return;
      player.addEffect(new MobEffectInstance(MobEffects.ABSORPTION, 200, 0));
      Vec3 at = player.position();
      for (LivingEntity e : foesNear(level, at, 5, player, null)) {
        if (isBig(e)) continue;
        Vec3 away = e.position().subtract(at).multiply(1, 0, 1).normalize();
        e.setDeltaMovement(away.x * 1.1, 0.4, away.z * 1.1);
        e.hurtMarked = true;
      }
      for (int i = 0; i < 48; i++) level.sendParticles(ParticleTypes.END_ROD, at.x, at.y + 0.6, at.z, 0, Math.cos(i * 0.131), 0.05, Math.sin(i * 0.131), 0.45);
      sound(level, at, SoundEvents.TOTEM_USE, 0.6F, 1.3F);
    });
  }

  // Tools

  @SubscribeEvent
  public static void onKnockback(LivingKnockBackEvent event) {
    if (dealing) event.setCanceled(true);
  }

  /** Hurts through the short safe time after a hit, and leaves that safe time as it was, so the next real hit counts in full. */
  private static void deal(ServerLevel level, Player player, LivingEntity foe, float amount, ResourceKey<DamageType> type) {
    if (!foe.isAlive() || !player.isAlive() || amount <= 0) return;   // hurting in the name of a player who died or left stops the server
    int safe = foe.invulnerableTime;
    dealing = true;
    try {
      float before = LAST_HURT.getFloat(foe);
      foe.invulnerableTime = 0;
      foe.hurt(new DamageSource(level.registryAccess().registryOrThrow(Registries.DAMAGE_TYPE).getHolderOrThrow(type), player), amount);
      foe.invulnerableTime = safe;
      LAST_HURT.setFloat(foe, before);
    } catch (IllegalAccessException e) {
      throw new IllegalStateException(e);
    } finally {
      dealing = false;
    }
  }

  @SubscribeEvent
  public static void onServerTick(TickEvent.ServerTickEvent event) {
    if (event.phase != TickEvent.Phase.START) return;
    now++;
    List<Later> due = new ArrayList<>(LATER);
    due.removeIf(l -> l.at > now);
    LATER.removeIf(l -> l.at <= now);
    due.forEach(l -> l.what.run());
    TRAILS.removeIf(t -> now - t.start > Numbers.EMBER_TIME.get());
    TRAILS.forEach(Fights::burn);
  }

  @SubscribeEvent
  public static void onPlayerTick(TickEvent.PlayerTickEvent event) {
    if (event.phase != TickEvent.Phase.END || event.player.level().isClientSide()) return;
    Fighter fighter = FIGHTERS.get(event.player.getUUID());
    if (fighter == null || fighter.steps == 0) return;
    if (now > fighter.rhythmEnds || !holds(event.player, Power.BATTLE_RHYTHM)) setSteps(event.player, fighter, 0);
  }

  @SubscribeEvent
  public static void onLeave(PlayerEvent.PlayerLoggedOutEvent event) {
    TRAILS.removeIf(t -> t.owner == event.getEntity());
    Fighter fighter = FIGHTERS.get(event.getEntity().getUUID());
    if (fighter != null) fighter.steps = 0;   // the speed itself is never saved
  }

  @SubscribeEvent
  public static void onStop(ServerStoppedEvent event) {
    FIGHTERS.clear();
    COLD.clear();
    LATER.clear();
    TRAILS.clear();
  }

  private static boolean holds(Player player, Power power) {
    return OathfallEnchants.has(player.getMainHandItem(), power) || OathfallEnchants.has(player.getOffhandItem(), power);
  }

  private static Fighter fighter(Player player) {
    return FIGHTERS.computeIfAbsent(player.getUUID(), id -> new Fighter());
  }

  private static boolean ready(Fighter fighter, Power power) {
    return now >= fighter.readyAt.getOrDefault(power, 0L);
  }

  private static void wait(Fighter fighter, Power power, int ticks) {
    fighter.readyAt.put(power, now + ticks);
  }

  private static void later(int ticks, Runnable what) {
    LATER.add(new Later(now + ticks, what));
  }

  private static Vec3 middle(LivingEntity e) {
    return e.position().add(0, e.getBbHeight() * 0.6, 0);
  }

  private static void line(ServerLevel level, ParticleOptions look, Vec3 from, Vec3 to, double gap) {
    int n = Math.max(1, (int) (from.distanceTo(to) / gap));
    for (int i = 0; i <= n; i++) {
      Vec3 p = from.lerp(to, i / (double) n);
      level.sendParticles(look, p.x, p.y, p.z, 1, 0.02, 0.02, 0.02, 0);
    }
  }

  private static void ice(ServerLevel level, LivingEntity foe, int count) {
    Vec3 at = middle(foe);
    level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.BLUE_ICE.defaultBlockState()), at.x, at.y, at.z, count, foe.getBbWidth() / 2, foe.getBbHeight() / 3, foe.getBbWidth() / 2, 0.05);
  }

  private static void sound(ServerLevel level, Vec3 at, SoundEvent sound, float volume, float pitch) {
    level.playSound(null, at.x, at.y, at.z, sound, SoundSource.PLAYERS, volume, pitch);
  }

  private static ResourceKey<DamageType> damageType(String name) {
    return ResourceKey.create(Registries.DAMAGE_TYPE, new ResourceLocation(OathfallEnchants.ID, name));
  }

  private Fights() {}
}

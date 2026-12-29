package oathfall.fruits;

import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.LinkedHashMap;
import java.util.Map;
import spmovesets.spmovesets.Spmovesets;
import spmovesets.spmovesets.movesets.FruitUtils;
import java.util.Set;
import java.util.UUID;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageTypes;
import net.minecraft.world.entity.OwnableEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.npc.AbstractVillager;
import net.minecraftforge.event.entity.living.LivingAttackEvent;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraftforge.event.AnvilUpdateEvent;
import net.minecraftforge.event.ItemAttributeModifierEvent;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.MobType;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.item.enchantment.EnchantmentHelper;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.PickaxeItem;
import net.minecraft.world.item.ShovelItem;
import net.minecraft.world.item.HoeItem;
import net.minecraft.world.item.ProjectileWeaponItem;
import net.minecraft.world.item.TridentItem;
import net.minecraft.world.item.enchantment.Enchantments;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.event.entity.player.PlayerInteractEvent;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.living.LivingHurtEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;
import net.minecraftforge.fml.loading.FMLPaths;
import net.minecraftforge.registries.ForgeRegistries;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * Fruit moves do fixed damage. Here they are multiplied by the player's "gear power": the best of their melee
 * damage (with Sharpness), their bow or crossbow damage and their best school spell power, which armor and jewelry raise too.
 * ("generic" spell power is left out: its base value is 100.) Fruit power from gear multiplies that again (see FruitPower).
 */
@Mod("oathfall_fruits")
public class OathfallFruits {
  static final Logger LOG = LoggerFactory.getLogger("fruits");

  public static class Settings {
    public boolean spellsOff = true;
    /** Gear power at or below this leaves a move at its own damage (6 is an iron sword). */
    public double baseline = 6;
    /** Extra share of damage for each point of gear power above the baseline. */
    public double perPoint = 0.12;
    public double maxFactor = 4;
    /** Weapon damage counts this much more than spell power: end-game weapons have smaller numbers than staffs. */
    public double meleeWeight = 1.4;
    /** The same for spell power, so that a staff is worth about as much as a sword of its tier. */
    public double spellWeight = 1.4;
    /** And for the damage of bows and crossbows, whose numbers are already about a sword's after its weight. */
    public double rangedWeight = 1;
    /** Every weapon in the main hand adds this, so that even the weakest one helps the fruit. */
    public double weaponBonus = 0.1;
    /** Extra attack damage on the fruit's own weapon, the reward for having every move. */
    public double fruitWeaponBonus = 6;
    /** Every move's damage, so that the fruit adds a real share of a fight next to the weapon. */
    public double moveDamage = 1.8;
    /** And per fruit on top, to even out the thirteen. A fruit that is not listed has 1. */
    public Map<String, Double> fruitDamage = new LinkedHashMap<>(Map.ofEntries(Map.entry("NITA", 1.1), Map.entry("NEBU", 1.1),
        Map.entry("LECTRO", 1.5), Map.entry("ZYRA", 0.85), Map.entry("SONNA", 1.5), Map.entry("DARKY", 1.3), Map.entry("VITA", 1.5), Map.entry("FRYDA", 1.5),
        Map.entry("GODDY", 1.5), Map.entry("ATSU", 1.5), Map.entry("OPE", 1.5), Map.entry("PYRO", 2.4)));
    /** How long the wait for a move is after its first and its second awakening. */
    public double[] awakenedWait = {0.8, 0.65};
    /** What each awakening adds to the damage of every move. */
    public double awakenedPower = 0.03;
    /** Whether moves can hit other players. Off: a partner is safe without making a party. */
    public boolean friendlyFire = false;
    /** The chance that a chest holds a key for the village altars. */
    public double altarKeyChance = 0.015;
    public boolean logHits = false;
  }

  private static Settings settings;

  public static synchronized Settings settings() {
    if (settings != null) return settings;
    Path file = FMLPaths.CONFIGDIR.get().resolve("oathfall_fruits.json");
    Gson gson = new GsonBuilder().setPrettyPrinting().create();
    try {
      if (Files.exists(file)) settings = gson.fromJson(Files.readString(file), Settings.class);
      else {
        settings = new Settings();
        Files.writeString(file, gson.toJson(settings));
      }
    } catch (IOException e) {
      throw new IllegalStateException("Cannot read " + file, e);
    }
    return settings;
  }

  /** A player's game always starts with the fruit on, while the server remembers it off: then no number key did anything. */
  private void fruitOn(PlayerEvent.PlayerLoggedInEvent event) {
    event.getEntity().getCapability(Spmovesets.FRUIT_ABILITY).ifPresent(fruit -> fruit.setActive(true));
  }

  public OathfallFruits() {
    settings();
    FruitPower.register(FMLJavaModLoadingContext.get().getModEventBus());
    FruitGear.register(FMLJavaModLoadingContext.get().getModEventBus());
    MinecraftForge.EVENT_BUS.addListener(Altar::keysInChests);
    MinecraftForge.EVENT_BUS.addListener(this::fruitOn);
    MinecraftForge.EVENT_BUS.addListener(this::awakenings);
    MinecraftForge.EVENT_BUS.addListener(FruitBook::joined);
    MinecraftForge.EVENT_BUS.addListener(this::repair);
    MinecraftForge.EVENT_BUS.addListener(EventPriority.HIGH, this::scale);
    MinecraftForge.EVENT_BUS.addListener(this::weapon);
    MinecraftForge.EVENT_BUS.addListener(this::oldOffers);
    MinecraftForge.EVENT_BUS.addListener(EventPriority.HIGHEST, this::spare);
  }

  /** Whether this damage is a fruit move's. "generic" with a player behind it only comes from one (see OwnedDamageMixin). */
  private static boolean fromFruit(DamageSource source) {
    ResourceLocation type = source.typeHolder().unwrapKey().map(key -> key.location()).orElse(null);
    return source.getEntity() instanceof ServerPlayer && type != null && (type.getNamespace().equals("spmovesets") || type.toString().equals("minecraft:generic"));
  }

  /** Moves hit everything around: tamed animals (cats, wolves, mounts) and villagers are left alone. */
  private void spare(LivingAttackEvent event) {
    if (!settings().friendlyFire && event.getEntity() instanceof Player other && event.getSource().getEntity() != other && fromFruit(event.getSource())) {
      event.setCanceled(true);
      return;
    }
    boolean friend = event.getEntity() instanceof OwnableEntity pet && pet.getOwnerUUID() != null || event.getEntity() instanceof AbstractVillager;
    if (friend && fromFruit(event.getSource())) event.setCanceled(true);
    // the burn and frost a move leaves behind have no attacker, so near a player they are put out instead
    else if (friend && (event.getSource().is(DamageTypes.ON_FIRE) || event.getSource().is(DamageTypes.FREEZE))
        && event.getEntity().level().getNearestPlayer(event.getEntity(), 48) != null) {
      event.getEntity().clearFire();
      event.getEntity().setTicksFrozen(0);
      event.setCanceled(true);
    }
  }

  /** Every second, because a new life starts with fresh stats. */
  private void awakenings(TickEvent.PlayerTickEvent event) {
    if (event.phase == TickEvent.Phase.END && event.player instanceof ServerPlayer player && player.tickCount % 20 == 0)
      FruitPower.showAwakenings(player, Growth.awakenings(player));
  }

  private void scale(LivingHurtEvent event) {
    if (!fromFruit(event.getSource()) || !(event.getSource().getEntity() instanceof ServerPlayer player) || event.getEntity() == player) return;
    ResourceLocation type = event.getSource().typeHolder().unwrapKey().map(key -> key.location()).orElse(null);
    double power = gearPower(player);
    Settings s = settings();
    double factor = factor(power, isWeapon(player.getMainHandItem()))
        * s.moveDamage * s.fruitDamage.getOrDefault(FruitUtils.getPlayerFruitType(player), 1.0);
    double fruitPower = FruitPower.of(player);
    double awakened = Growth.strength(player);
    factor *= fruitPower * awakened;
    if (s.logHits) LOG.info("{} {} on {}: {} x {} (gear {}, fruit power {}, awakened {})", player.getScoreboardName(), type, event.getEntity().getType(), event.getAmount(), factor, power, fruitPower, awakened);
    event.setAmount((float) (event.getAmount() * factor));
    Spells.fruitHit(player, event.getEntity());
  }

  /** A villager from before the mage gear went may still have it in its offers. */
  private void oldOffers(PlayerInteractEvent.EntityInteract event) {
    if (event.getTarget() instanceof AbstractVillager villager && !villager.level().isClientSide) villager.getOffers().removeIf(offer -> Removed.is(offer.getResult()));
  }

  private static final Set<String> WEAPONS = Set.of("colmillo_salamandra", "lanza_glacial", "pulseras_choque", "baston_tesla", "katana_niebla",
      "mazo_gravitatorio", "nodachi_cirujano", "cuchillas_festival", "aro_zodiacal", "baculo_arbol", "estoque_celuloide", "lanza_serafin", "guadana_heraldo");
  private static final UUID BONUS = UUID.fromString("5b0f4c52-9a1d-4f0e-8a53-0b7a2c1d6e91");

  private void weapon(ItemAttributeModifierEvent event) {
    ResourceLocation id = ForgeRegistries.ITEMS.getKey(event.getItemStack().getItem());
    if (event.getSlotType() != EquipmentSlot.MAINHAND || id == null || !id.getNamespace().equals("spmovesets") || !WEAPONS.contains(id.getPath())) return;
    event.addModifier(Attributes.ATTACK_DAMAGE, new AttributeModifier(BONUS, "Fruit weapon", settings().fruitWeaponBonus, AttributeModifier.Operation.ADDITION));
  }

  /** The mod repairs a fruit weapon with its fruit's orb, and orbs do not drop here. Each diamond gives back a quarter. */
  private void repair(AnvilUpdateEvent event) {
    ItemStack weapon = event.getLeft();
    ResourceLocation id = ForgeRegistries.ITEMS.getKey(weapon.getItem());
    if (id == null || !id.getNamespace().equals("spmovesets") || !WEAPONS.contains(id.getPath()) || !weapon.isDamaged() || !event.getRight().is(Items.DIAMOND)) return;
    int quarter = weapon.getMaxDamage() / 4;
    int diamonds = Math.min(event.getRight().getCount(), (weapon.getDamageValue() + quarter - 1) / quarter);
    ItemStack repaired = weapon.copy();
    repaired.setDamageValue(Math.max(0, weapon.getDamageValue() - diamonds * quarter));
    event.setOutput(repaired);
    event.setMaterialCost(diamonds);
    event.setCost(diamonds);
  }

  private static final ResourceLocation RANGED_DAMAGE = new ResourceLocation("ranged_weapon", "damage");

  /** Anything meant to hit or shoot with: not pickaxes, shovels or hoes. */
  public static boolean isWeapon(ItemStack stack) {
    Item item = stack.getItem();
    if (item instanceof PickaxeItem || item instanceof ShovelItem || item instanceof HoeItem) return false;
    if (item instanceof ProjectileWeaponItem || item instanceof TridentItem) return true;
    return stack.getAttributeModifiers(EquipmentSlot.MAINHAND).keySet().stream().anyMatch(a -> a == Attributes.ATTACK_DAMAGE || spellSchool(a));
  }

  private static boolean spellSchool(Attribute attribute) {
    ResourceLocation id = ForgeRegistries.ATTRIBUTES.getKey(attribute);
    return id != null && id.getNamespace().equals("spell_power") && !id.getPath().contains("critical") && !id.getPath().equals("haste") && !id.getPath().equals("generic");
  }

  static double factor(double power, boolean weapon) {
    Settings s = settings();
    return Math.min(s.maxFactor, 1 + s.perPoint * Math.max(0, power - s.baseline) + (weapon ? s.weaponBonus : 0));
  }

  private static double power(double attack, double spell, double ranged, ItemStack held) {
    Settings s = settings();
    double melee = attack + EnchantmentHelper.getDamageBonus(held, MobType.UNDEFINED);
    double shot = ranged * (1 + 0.1 * EnchantmentHelper.getItemEnchantmentLevel(Enchantments.POWER_ARROWS, held));
    return Math.max(shot * s.rangedWeight, Math.max(melee * s.meleeWeight, spell * s.spellWeight));
  }

  static double gearPower(ServerPlayer player) {
    double spell = 0, ranged = 0;
    for (Attribute attribute : ForgeRegistries.ATTRIBUTES.getValues()) {
      AttributeInstance value = player.getAttribute(attribute);
      if (value == null) continue;
      if (spellSchool(attribute)) spell = Math.max(spell, value.getValue());
      else if (RANGED_DAMAGE.equals(ForgeRegistries.ATTRIBUTES.getKey(attribute))) ranged = value.getValue();
    }
    return power(player.getAttributeValue(Attributes.ATTACK_DAMAGE), spell, ranged, player.getMainHandItem());
  }

  /** What a weapon gives by itself, without armor, jewelry or skills. */
  static double itemFactor(ItemStack stack) {
    double attack = 1, spell = 0, ranged = 0;
    for (var entry : stack.getAttributeModifiers(EquipmentSlot.MAINHAND).entries()) {
      double amount = entry.getValue().getAmount();
      if (entry.getKey() == Attributes.ATTACK_DAMAGE) attack += amount;
      else if (spellSchool(entry.getKey())) spell = Math.max(spell, amount);
      else if (RANGED_DAMAGE.equals(ForgeRegistries.ATTRIBUTES.getKey(entry.getKey()))) ranged += amount;
    }
    return factor(power(attack, spell, ranged, stack), true);
  }
}

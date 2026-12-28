package oathfall.fruits;

import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Set;
import java.util.UUID;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.OwnableEntity;
import net.minecraft.world.entity.npc.AbstractVillager;
import net.minecraftforge.event.entity.living.LivingAttackEvent;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraftforge.event.ItemAttributeModifierEvent;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.MobType;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.item.enchantment.EnchantmentHelper;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.entity.living.LivingHurtEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.loading.FMLPaths;
import net.minecraftforge.registries.ForgeRegistries;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * Fruit moves do fixed damage. Here they are multiplied by the player's "gear power": the higher of the melee
 * damage of what they hold (with Sharpness) and their best school spell power, which armor and jewelry raise too.
 * ("generic" spell power is left out: its base value is 100.)
 */
@Mod("oathfall_fruits")
public class OathfallFruits {
  private static final Logger LOG = LoggerFactory.getLogger("fruits");

  public static class Settings {
    public boolean spellsOff = true;
    /** Gear power at or below this leaves a move at its own damage (6 is an iron sword). */
    public double baseline = 6;
    /** Extra share of damage for each point of gear power above the baseline. */
    public double perPoint = 0.12;
    public double maxFactor = 4;
    /** Weapon damage counts this much more than spell power: end-game weapons have smaller numbers than staffs. */
    public double meleeWeight = 1.4;
    /** Extra attack damage on the fruit's own weapon, the reward for having every move. */
    public double fruitWeaponBonus = 6;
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

  public OathfallFruits() {
    settings();
    MinecraftForge.EVENT_BUS.addListener(EventPriority.HIGH, this::scale);
    MinecraftForge.EVENT_BUS.addListener(this::weapon);
    MinecraftForge.EVENT_BUS.addListener(EventPriority.HIGHEST, this::spare);
  }

  /** Whether this damage is a fruit move's. "generic" with a player behind it only comes from one (see OwnedDamageMixin). */
  private static boolean fromFruit(DamageSource source) {
    ResourceLocation type = source.typeHolder().unwrapKey().map(key -> key.location()).orElse(null);
    return source.getEntity() instanceof ServerPlayer && type != null && (type.getNamespace().equals("spmovesets") || type.toString().equals("minecraft:generic"));
  }

  /** Moves hit everything around: tamed animals (cats, wolves, mounts) and villagers are left alone. */
  private void spare(LivingAttackEvent event) {
    boolean friend = event.getEntity() instanceof OwnableEntity pet && pet.getOwnerUUID() != null || event.getEntity() instanceof AbstractVillager;
    if (friend && fromFruit(event.getSource())) event.setCanceled(true);
  }

  private void scale(LivingHurtEvent event) {
    if (!fromFruit(event.getSource()) || !(event.getSource().getEntity() instanceof ServerPlayer player) || event.getEntity() == player) return;
    ResourceLocation type = event.getSource().typeHolder().unwrapKey().map(key -> key.location()).orElse(null);
    double power = gearPower(player);
    Settings s = settings();
    double factor = Math.min(s.maxFactor, 1 + s.perPoint * Math.max(0, power - s.baseline));
    if (s.logHits) LOG.info("{} {} on {}: {} x {} (gear {})", player.getScoreboardName(), type, event.getEntity().getType(), event.getAmount(), factor, power);
    event.setAmount((float) (event.getAmount() * factor));
  }

  private static final Set<String> WEAPONS = Set.of("colmillo_salamandra", "lanza_glacial", "pulseras_choque", "baston_tesla", "katana_niebla",
      "mazo_gravitatorio", "nodachi_cirujano", "cuchillas_festival", "aro_zodiacal", "baculo_arbol", "estoque_celuloide", "lanza_serafin", "guadana_heraldo");
  private static final UUID BONUS = UUID.fromString("5b0f4c52-9a1d-4f0e-8a53-0b7a2c1d6e91");

  private void weapon(ItemAttributeModifierEvent event) {
    ResourceLocation id = ForgeRegistries.ITEMS.getKey(event.getItemStack().getItem());
    if (event.getSlotType() != EquipmentSlot.MAINHAND || id == null || !id.getNamespace().equals("spmovesets") || !WEAPONS.contains(id.getPath())) return;
    event.addModifier(Attributes.ATTACK_DAMAGE, new AttributeModifier(BONUS, "Fruit weapon", settings().fruitWeaponBonus, AttributeModifier.Operation.ADDITION));
  }

  static double gearPower(ServerPlayer player) {
    double melee = player.getAttributeValue(Attributes.ATTACK_DAMAGE) + EnchantmentHelper.getDamageBonus(player.getMainHandItem(), MobType.UNDEFINED);
    double spell = 0;
    for (Attribute attribute : ForgeRegistries.ATTRIBUTES.getValues()) {
      ResourceLocation id = ForgeRegistries.ATTRIBUTES.getKey(attribute);
      if (id == null || !id.getNamespace().equals("spell_power") || id.getPath().contains("critical") || id.getPath().equals("haste") || id.getPath().equals("generic")) continue;
      AttributeInstance value = player.getAttribute(attribute);
      if (value != null) spell = Math.max(spell, value.getValue());
    }
    return Math.max(melee * settings().meleeWeight, spell);
  }
}

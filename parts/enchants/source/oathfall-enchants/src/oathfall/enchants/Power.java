package oathfall.enchants;

import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.TagKey;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.item.ArmorItem;
import net.minecraft.world.item.AxeItem;
import net.minecraft.world.item.DiggerItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ProjectileWeaponItem;
import net.minecraft.world.item.SwordItem;

/** The eight powers. A weapon holds one weapon power at most. */
enum Power {
  CHAIN_LIGHTNING(EquipmentSlot.MAINHAND),
  FROSTBITE(EquipmentSlot.MAINHAND),
  BATTLE_RHYTHM(EquipmentSlot.MAINHAND),
  MAELSTROM(EquipmentSlot.MAINHAND),
  RESTLESS_SOULS(EquipmentSlot.MAINHAND),
  LIFESTEAL(EquipmentSlot.MAINHAND),
  EMBER_STEP(EquipmentSlot.FEET),
  LAST_STAND(EquipmentSlot.CHEST);

  /** Weapons that neither their code nor their attack damage gives away. */
  private static final TagKey<Item> OTHER_WEAPONS = TagKey.create(Registries.ITEM, new ResourceLocation(OathfallEnchants.ID, "other_weapons"));

  final EquipmentSlot slot;

  Power(EquipmentSlot slot) {
    this.slot = slot;
  }

  boolean isForWeapons() {
    return slot == EquipmentSlot.MAINHAND;
  }

  boolean fits(Item item) {
    if (!isForWeapons()) return item instanceof ArmorItem armor && armor.getEquipmentSlot() == slot;
    if (item instanceof SwordItem || item instanceof AxeItem || item instanceof ProjectileWeaponItem || item.builtInRegistryHolder().is(OTHER_WEAPONS)) return true;
    boolean tool = item instanceof DiggerItem || item.getMaxStackSize() > 1;
    return !tool && item.getDefaultAttributeModifiers(EquipmentSlot.MAINHAND).containsKey(Attributes.ATTACK_DAMAGE);
  }
}

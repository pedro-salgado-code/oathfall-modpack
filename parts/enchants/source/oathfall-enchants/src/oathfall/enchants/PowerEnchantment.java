package oathfall.enchants;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.enchantment.Enchantment;
import net.minecraft.world.item.enchantment.EnchantmentCategory;

/** One level, only from our own loot: no enchanting table, infuser, villager or random chest book offers it. */
class PowerEnchantment extends Enchantment {
  final Power power;

  PowerEnchantment(Power power) {
    super(Rarity.RARE, EnchantmentCategory.create("OATHFALL_" + power.name(), power::fits), new EquipmentSlot[] {power.slot});
    this.power = power;
  }

  @Override
  public boolean canEnchant(ItemStack stack) {
    return power.fits(stack.getItem());
  }

  @Override
  public boolean canApplyAtEnchantingTable(ItemStack stack) {
    return canEnchant(stack);
  }

  @Override
  protected boolean checkCompatibility(Enchantment other) {
    return super.checkCompatibility(other) && !(power.isForWeapons() && other instanceof PowerEnchantment o && o.power.isForWeapons());
  }

  @Override
  public boolean isTreasureOnly() {
    return true;
  }

  @Override
  public boolean isTradeable() {
    return false;
  }

  @Override
  public boolean isDiscoverable() {
    return false;
  }

  @Override
  public Component getFullname(int level) {
    return Component.translatable(getDescriptionId()).withStyle(ChatFormatting.GOLD);
  }
}

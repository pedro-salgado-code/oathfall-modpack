package oathfall.typhoon.mixin;

import net.minecraft.world.entity.LivingEntity;
import net.more_rpg_classes.enchantment.MRPGCEnchantments;
import net.spell_power.SpellPowerEnchanting;
import net.spell_power.api.SpellSchool;
import net.spell_power.internals.SchoolFilteredEnchantment;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Spell Power adds up enchantment bonuses from a fixed list of its own four enchantments.
 * Typhoon and Stonebloom (More RPG Library) are not on it, so they did nothing.
 */
@Mixin(value = SpellPowerEnchanting.class, remap = false)
public abstract class SchoolBonusMixin {
  @Inject(method = "schoolPowerEnchantmentBonus", at = @At("RETURN"), cancellable = true)
  private static void addMissing(SpellSchool school, LivingEntity entity, CallbackInfoReturnable<Double> cir) {
    double bonus = cir.getReturnValueD();
    for (SchoolFilteredEnchantment enchantment : new SchoolFilteredEnchantment[] {MRPGCEnchantments.TYPHOON, MRPGCEnchantments.STONEBLOOM}) {
      if (!enchantment.poweredSchools().contains(school)) continue;
      int level = SpellPowerEnchanting.getEnchantmentLevel(enchantment, entity);
      if (level > 0) bonus += enchantment.amplified(level);
    }
    cir.setReturnValue(bonus);
  }
}

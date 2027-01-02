package oathfall.nospellenchants.mixin;

import net.minecraft.world.item.enchantment.Enchantment;
import net.spell_engine.internals.cost.SpellInfinityEnchantment;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Spell Infinity does not look at its own setting here (isTradeable, isDiscoverable), so books in chests and trades could still have it. */
@Mixin(value = Enchantment.class, remap = false)
public class NotOfferedMixin {
  @Inject(method = {"m_6594_", "m_6592_"}, at = @At("HEAD"), cancellable = true)
  private void oathfall$notOffered(CallbackInfoReturnable<Boolean> result) {
    if ((Object) this instanceof SpellInfinityEnchantment) result.setReturnValue(false);
  }
}

package oathfall.fruits.mixin;

import net.minecraft.world.item.Item;
import net.spell_engine.api.item.ItemAttributeModifiers;
import net.spell_engine.utils.AttributeModifierUtil;
import oathfall.fruits.GearPlaces;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Class armor and weapons get their place too (see GearPlaces). */
@Mixin(value = AttributeModifierUtil.class, remap = false)
public class ClassGearMixin {
  @Inject(method = "itemModifiers", at = @At("RETURN"), cancellable = true)
  private static void place(Item item, CallbackInfoReturnable<ItemAttributeModifiers> result) {
    result.setReturnValue(GearPlaces.change(item, result.getReturnValue()));
  }
}

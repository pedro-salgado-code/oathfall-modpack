package oathfall.fruits.mixin;

import net.minecraft.world.item.ItemStack;
import oathfall.fruits.OathfallFruits;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import spmovesets.spmovesets.movesets.Elementos.Zyra.Ab1.ShockWavePunchHandler;

/** Zyra's punch moves stop working with a sword, axe, bow or trident in the hand. Here any weapon punches too. */
@Mixin(value = ShockWavePunchHandler.class, remap = false)
public class AnyWeaponPunchMixin {
  @Inject(method = "isValidForShockwave", at = @At("HEAD"), cancellable = true)
  private static void oathfall$weapons(ItemStack stack, CallbackInfoReturnable<Boolean> cir) {
    if (OathfallFruits.isWeapon(stack)) cir.setReturnValue(true);
  }
}

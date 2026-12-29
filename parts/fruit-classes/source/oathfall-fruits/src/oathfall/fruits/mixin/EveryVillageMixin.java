package oathfall.fruits.mixin;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** The mod gives a shrine to half of the villages. Here it is all of them. */
@Mixin(targets = "spmovesets.spmovesets.survival.world.santuario.SantuarioPlacement", remap = false)
public class EveryVillageMixin {
  @Inject(method = "hasShrine", at = @At("HEAD"), cancellable = true)
  private static void always(CallbackInfoReturnable<Boolean> cir) {
    cir.setReturnValue(true);
  }
}

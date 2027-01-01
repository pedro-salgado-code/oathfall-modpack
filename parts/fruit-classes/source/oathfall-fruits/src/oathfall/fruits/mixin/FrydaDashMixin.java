package oathfall.fruits.mixin;

import oathfall.fruits.MoveHit;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Coerce;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import spmovesets.spmovesets.movesets.Elementos.Fryda.Ab1.FrydaStep;

/** Tells which of Fryda's moves a dash belongs to. */
@Mixin(value = FrydaStep.class, remap = false)
public class FrydaDashMixin {
  @Inject(method = "hit", at = @At("HEAD"))
  private static void oathfall$whose(@Coerce Object dash, @Coerce Object victim, int tick, CallbackInfo ci) {
    MoveHit.dashHits(dash);
  }
}

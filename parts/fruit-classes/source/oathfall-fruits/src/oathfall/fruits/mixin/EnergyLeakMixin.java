package oathfall.fruits.mixin;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import spmovesets.spmovesets.movesets.energy.EnergyManager;

/** Energy leaks half as fast: a full bar lasts 20 seconds at level 1, 40 at levels 2 and 3. The handbook's table reads this too. */
@Mixin(value = EnergyManager.class, remap = false)
public class EnergyLeakMixin {
  @Inject(method = "getDrainInterval", at = @At("RETURN"), cancellable = true)
  private static void oathfall$slower(int level, CallbackInfoReturnable<Integer> ticks) {
    if (EnergyManager.doesDrain(level)) ticks.setReturnValue(ticks.getReturnValue() * 2);
  }
}

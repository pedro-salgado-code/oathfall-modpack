package oathfall.fruits.mixin;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.Constant;
import org.spongepowered.asm.mixin.injection.ModifyConstant;
import spmovesets.spmovesets.movesets.meditation.client.MeditationScreen;

/** One word on the trial screen is Spanish inside the mod's code, so its text file cannot change it. */
@Mixin(value = MeditationScreen.class, remap = false)
public class MissesMixin {
  @ModifyConstant(method = "renderScore", constant = @Constant(stringValue = "Errores"))
  private String oathfall$misses(String spanish) {
    return "Misses";
  }
}

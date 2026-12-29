package oathfall.fruits.mixin;

import net.minecraft.world.level.Level;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/** Nothing destroys an altar, and a diamond pickaxe takes it along. The mod only does so in its Survival world mode. */
@Mixin(targets = "spmovesets.spmovesets.survival.GachaHarvest", remap = false)
public class AltarStaysMixin {
  @Redirect(method = "*", require = 2, at = @At(value = "INVOKE", target = "Lspmovesets/spmovesets/survival/SurvivalMode;isOn(Lnet/minecraft/world/level/Level;)Z"))
  private static boolean on(Level level) {
    return true;
  }
}

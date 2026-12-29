package oathfall.fruits.mixin;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyVariable;
import spmovesets.spmovesets.survival.SurvivalMode;
import spmovesets.spmovesets.survival.WorldMode;

/**
 * SPMovesets gives every single player world its Survival mode, with its own kit, recipes, shop and loot, and every
 * server its Server mode. The pack has its own rules for all of that, so every world is in Server mode, also the ones made before.
 */
@Mixin(value = SurvivalMode.class, remap = false)
public class ServerModeMixin {
  @ModifyVariable(method = "setServer", at = @At("HEAD"), argsOnly = true)
  private static WorldMode oathfall$always(WorldMode mode) {
    return WorldMode.SERVER;
  }
}

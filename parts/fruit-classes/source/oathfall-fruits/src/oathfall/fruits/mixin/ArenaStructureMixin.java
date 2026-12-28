package oathfall.fruits.mixin;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/** The same for the part of the world generator that places the arenas. */
@Mixin(targets = "spmovesets.spmovesets.survival.world.arena.BossArenaStructure", remap = false)
public class ArenaStructureMixin {
  @Redirect(method = "*", require = 1, at = @At(value = "INVOKE", target = "Lspmovesets/spmovesets/survival/SurvivalMode;isOnServer()Z"))
  private boolean onServer() {
    return true;
  }
}

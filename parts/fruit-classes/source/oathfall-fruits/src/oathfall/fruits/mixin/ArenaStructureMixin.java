package oathfall.fruits.mixin;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/** The same for the parts of the world generator that place the arenas and the village shrines with their altars. */
@Mixin(targets = {"spmovesets.spmovesets.survival.world.arena.BossArenaStructure",
    "spmovesets.spmovesets.survival.world.santuario.SantuarioVillageStructure"}, remap = false)
public class ArenaStructureMixin {
  @Redirect(method = "*", require = 1, at = @At(value = "INVOKE", target = "Lspmovesets/spmovesets/survival/SurvivalMode;isOnServer()Z"))
  private boolean onServer() {
    return true;
  }
}

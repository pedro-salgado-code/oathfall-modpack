package oathfall.fruits.mixin;

import net.minecraft.world.level.Level;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/**
 * SPMovesets only builds its boss arenas in its Survival world mode, which also brings its own loot, shrines,
 * starting kit and shop. The pack stays in Server mode, and only the arena code is told otherwise.
 */
@Mixin(targets = {
    "spmovesets.spmovesets.survival.world.arena.ArenaManager",
    "spmovesets.spmovesets.survival.world.arena.ArenaStructureCommands",
    "spmovesets.spmovesets.survival.world.arena.ArenaMapTrade",
    "spmovesets.spmovesets.survival.world.realm.RealmPortals"}, remap = false)
public class ArenaWorldMixin {
  @Redirect(method = "*", require = 0, at = @At(value = "INVOKE", target = "Lspmovesets/spmovesets/survival/SurvivalMode;isOnServer()Z"))
  private static boolean onServer() {
    return true;
  }

  @Redirect(method = "*", require = 0, at = @At(value = "INVOKE", target = "Lspmovesets/spmovesets/survival/SurvivalMode;isOn(Lnet/minecraft/world/level/Level;)Z"))
  private static boolean on(Level level) {
    return true;
  }
}

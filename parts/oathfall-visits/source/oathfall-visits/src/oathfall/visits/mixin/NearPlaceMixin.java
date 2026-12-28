package oathfall.visits.mixin;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.levelgen.structure.StructureStart;
import oathfall.visits.Visits;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Dungeon Difficulty asks this for the danger title, the monsters and the chests of a place. */
@Mixin(targets = "net.dungeon_difficulty.logic.PatternMatching", remap = false)
public class NearPlaceMixin {
  @Inject(method = "isInsideStructure", at = @At("RETURN"), cancellable = true)
  private static void oathfall$onlyNear(ServerLevel level, BlockPos pos, StructureStart start, CallbackInfoReturnable<Boolean> result) {
    if (result.getReturnValue() && !Visits.isAt(level, pos, start)) result.setReturnValue(false);
  }
}

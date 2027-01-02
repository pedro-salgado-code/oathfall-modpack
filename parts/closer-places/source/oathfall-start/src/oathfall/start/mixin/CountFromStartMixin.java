package oathfall.start.mixin;

import com.faboslav.structurify.common.world.level.structure.checks.StructureDistanceFromWorldCenterCheck;
import net.minecraft.core.BlockPos;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.ChunkPos;
import net.minecraftforge.server.ServerLifecycleHooks;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyVariable;

/**
 * The start village can be thousands of blocks from 0 0, and then places of late acts stood beside it.
 * Every place with a distance is in the Overworld (parts/act-distances/distances.json).
 */
@Mixin(value = StructureDistanceFromWorldCenterCheck.class, remap = false)
public class CountFromStartMixin {
  @ModifyVariable(method = "checkDistanceFromWorldCenter", at = @At("HEAD"), argsOnly = true, remap = false)
  private static ChunkPos fromStart(ChunkPos pos) {
    MinecraftServer server = ServerLifecycleHooks.getCurrentServer();
    ServerLevel overworld = server == null ? null : server.m_129783_();
    if (overworld == null) return pos;
    BlockPos start = overworld.m_220360_();
    return new ChunkPos(pos.f_45578_ - (start.m_123341_() >> 4), pos.f_45579_ - (start.m_123343_() >> 4));
  }
}

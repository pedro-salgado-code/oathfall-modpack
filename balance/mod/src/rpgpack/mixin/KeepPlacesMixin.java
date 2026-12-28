package rpgpack.mixin;

import com.faboslav.structurify.common.api.StructurifyStructure;
import com.faboslav.structurify.common.world.level.structure.checks.StructureChecker;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.LevelHeightAccessor;
import net.minecraft.world.level.biome.BiomeSource;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.levelgen.RandomState;
import net.minecraft.world.level.levelgen.structure.StructureStart;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Structurify also checks finished places on every lookup, against a list that is empty after a restart, and erases
 * the ones that fail. Lookups pass the level itself; while land is created it is the new chunk, and that check stays.
 */
@Mixin(value = StructureChecker.class, remap = false)
public class KeepPlacesMixin {
  @Inject(
      method = "checkStructure(Lnet/minecraft/world/level/levelgen/structure/StructureStart;Lnet/minecraft/resources/ResourceLocation;Lcom/faboslav/structurify/common/api/StructurifyStructure;Lnet/minecraft/world/level/chunk/ChunkGenerator;Lnet/minecraft/world/level/LevelHeightAccessor;Lnet/minecraft/world/level/levelgen/RandomState;Lnet/minecraft/world/level/biome/BiomeSource;)Z",
      at = @At("HEAD"), cancellable = true)
  private static void rpgpack$keepFinishedPlaces(
      StructureStart start, ResourceLocation id, StructurifyStructure structure, ChunkGenerator generator,
      LevelHeightAccessor height, RandomState random, BiomeSource biomes, CallbackInfoReturnable<Boolean> result) {
    if (height instanceof ServerLevel) result.setReturnValue(true);
  }
}

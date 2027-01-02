package oathfall.start.mixin;

import com.bobmowzie.mowziesmobs.server.world.feature.structure.MowzieStructure;
import java.util.Set;
import net.minecraft.core.Holder;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.levelgen.structure.Structure;
import oathfall.start.Land;
import oathfall.start.Planner;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Mowzie's Mobs checks the land of its places (the Umvuthana grove, Frostmaw's lair) itself. What the compass plans may stand anywhere. */
@Mixin(value = MowzieStructure.class, remap = false)
public class MowzieLandMixin implements Land {
  @Shadow private Set<Holder<Biome>> allowedBiomes;

  @Inject(method = "checkLocation(Lnet/minecraft/world/level/levelgen/structure/Structure$GenerationContext;)Z", at = @At("HEAD"), cancellable = true, remap = false)
  private void anyLand(Structure.GenerationContext context, CallbackInfoReturnable<Boolean> answer) {
    if (Planner.planning()) answer.setReturnValue(true);
  }

  @Override
  public boolean oathfall$likes(Holder<Biome> biome) {
    return allowedBiomes != null && allowedBiomes.contains(biome);
  }
}

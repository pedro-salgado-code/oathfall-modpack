package oathfall.fruits.mixin;

import java.util.Optional;
import net.minecraft.world.level.levelgen.structure.Structure;
import oathfall.fruits.Altar;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Every village has a shrine with an altar where the land allows it. m_262864_ is findValidGenerationPoint. */
@Mixin(Structure.class)
public class VillageShrineMixin {
  @Inject(method = "m_262864_", at = @At("RETURN"), cancellable = true, remap = false)
  private void oathfall$shrine(Structure.GenerationContext context, CallbackInfoReturnable<Optional<Structure.GenerationStub>> cir) {
    if (cir.getReturnValue().isPresent()) cir.setReturnValue(Optional.of(Altar.withShrine((Structure) (Object) this, context, cir.getReturnValue().get())));
  }
}

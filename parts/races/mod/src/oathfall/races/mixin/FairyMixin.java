package oathfall.races.mixin;

import net.elementary.races.FairyAbilities;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyArg;

/** Grove Blessing gives Regeneration II to the fairy and to allies. Effect levels count from 0, so 1 is level II. */
@Mixin(value = FairyAbilities.class, remap = false)
public class FairyMixin {
  @ModifyArg(method = "start", at = @At(value = "INVOKE", target = "Lnet/elementary/races/talents/OrcTalentEffects;effect(Lnet/minecraft/world/entity/LivingEntity;Lnet/minecraft/world/effect/MobEffect;II)Z"), index = 3, require = 2)
  private static int oathfall$groveRegeneration(int level) {
    return 1;
  }
}

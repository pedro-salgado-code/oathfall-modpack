package oathfall.races.mixin;

import net.elementary.races.talents.GiantTalentEffects;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyArg;

/** The monolith is slowed less and gets Absorption II, the titan marches with Speed II. Effect levels count from 0, so 1 is level II. */
@Mixin(value = GiantTalentEffects.class, remap = false)
public class GiantMixin {
  @ModifyArg(method = "activate", at = @At(value = "INVOKE", target = "Lnet/elementary/races/talents/OrcTalentEffects;effect(Lnet/minecraft/world/entity/LivingEntity;Lnet/minecraft/world/effect/MobEffect;II)Z", ordinal = 1), index = 3)
  private static int oathfall$monolithSlowness(int level) {
    return 0;
  }

  @ModifyArg(method = "activate", at = @At(value = "INVOKE", target = "Lnet/elementary/races/talents/OrcTalentEffects;effect(Lnet/minecraft/world/entity/LivingEntity;Lnet/minecraft/world/effect/MobEffect;II)Z", ordinal = 2), index = 3)
  private static int oathfall$monolithAbsorption(int level) {
    return 1;
  }

  @ModifyArg(method = "activate", at = @At(value = "INVOKE", target = "Lnet/elementary/races/talents/OrcTalentEffects;effect(Lnet/minecraft/world/entity/LivingEntity;Lnet/minecraft/world/effect/MobEffect;II)Z", ordinal = 3), index = 3)
  private static int oathfall$marchSpeed(int level) {
    return 1;
  }
}

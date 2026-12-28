package oathfall.races.mixin;

import net.elementary.races.talents.OrcTalentEffects;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyArg;

/** War cries give Strength II, Ancestral Fury Strength III and Speed II. Effect levels count from 0, so 1 is level II. */
@Mixin(value = OrcTalentEffects.class, remap = false)
public class OrcMixin {
  @ModifyArg(method = "cast", at = @At(value = "INVOKE", target = "Lnet/elementary/races/talents/OrcTalentEffects;effect(Lnet/minecraft/world/entity/LivingEntity;Lnet/minecraft/world/effect/MobEffect;II)Z", ordinal = 0), index = 3)
  private static int oathfall$warCry(int level) {
    return 1;
  }

  @ModifyArg(method = "cast", at = @At(value = "INVOKE", target = "Lnet/elementary/races/talents/OrcTalentEffects;effect(Lnet/minecraft/world/entity/LivingEntity;Lnet/minecraft/world/effect/MobEffect;II)Z", ordinal = 1), index = 3)
  private static int oathfall$finals(int level) {
    return level + 1;
  }

  @ModifyArg(method = "cast", at = @At(value = "INVOKE", target = "Lnet/elementary/races/talents/OrcTalentEffects;effect(Lnet/minecraft/world/entity/LivingEntity;Lnet/minecraft/world/effect/MobEffect;II)Z", ordinal = 2), index = 3)
  private static int oathfall$furySpeed(int level) {
    return 1;
  }

  @ModifyArg(method = "cast", at = @At(value = "INVOKE", target = "Lnet/elementary/races/talents/OrcTalentEffects;effect(Lnet/minecraft/world/entity/LivingEntity;Lnet/minecraft/world/effect/MobEffect;II)Z", ordinal = 4), index = 3)
  private static int oathfall$hordeAllies(int level) {
    return 1;
  }
}

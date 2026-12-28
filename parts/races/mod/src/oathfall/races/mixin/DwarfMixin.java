package oathfall.races.mixin;

import net.elementary.races.talents.DwarfTalentEffects;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyArg;

/** Every dwarf power gives Resistance II. Effect levels count from 0, so 1 is level II. */
@Mixin(value = DwarfTalentEffects.class, remap = false)
public class DwarfMixin {
  @ModifyArg(method = "cast", at = @At(value = "INVOKE", target = "Lnet/minecraft/world/effect/MobEffectInstance;<init>(Lnet/minecraft/world/effect/MobEffect;II)V", ordinal = 0), index = 2)
  private static int oathfall$stoneSkin(int level) {
    return 1;
  }

  @ModifyArg(method = "cast", at = @At(value = "INVOKE", target = "Lnet/elementary/races/talents/OrcTalentEffects;effect(Lnet/minecraft/world/entity/LivingEntity;Lnet/minecraft/world/effect/MobEffect;II)Z", ordinal = 0), index = 3)
  private static int oathfall$finals(int level) {
    return 1;
  }
}

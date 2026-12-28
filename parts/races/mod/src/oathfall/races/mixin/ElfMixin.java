package oathfall.races.mixin;

import net.elementary.races.talents.ElfTalentEffects;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyArg;

/** Every elf power gives Speed II, and Ancestral Shelter Absorption II. Effect levels count from 0, so 1 is level II. */
@Mixin(value = ElfTalentEffects.class, remap = false)
public class ElfMixin {
  @ModifyArg(method = "activate", at = @At(value = "INVOKE", target = "Lnet/minecraft/world/effect/MobEffectInstance;<init>(Lnet/minecraft/world/effect/MobEffect;II)V", ordinal = 0), index = 2)
  private static int oathfall$speed(int level) {
    return 1;
  }

  @ModifyArg(method = "activate", at = @At(value = "INVOKE", target = "Lnet/minecraft/world/effect/MobEffectInstance;<init>(Lnet/minecraft/world/effect/MobEffect;II)V", ordinal = 3), index = 2)
  private static int oathfall$absorption(int level) {
    return 1;
  }
}

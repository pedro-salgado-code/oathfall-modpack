package oathfall.races.mixin;

import net.elementary.races.TieflingAbilities;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyArg;

/** Infernal Awakening gives Absorption II, Infernal Doom Slowness II. Effect levels count from 0, so 1 is level II. */
@Mixin(value = TieflingAbilities.class, remap = false)
public class TieflingMixin {
  @ModifyArg(method = "flame", at = @At(value = "INVOKE", target = "Lnet/elementary/races/talents/OrcTalentEffects;effect(Lnet/minecraft/world/entity/LivingEntity;Lnet/minecraft/world/effect/MobEffect;II)Z", ordinal = 1), index = 3)
  private static int oathfall$awakeningAbsorption(int level) {
    return 1;
  }

  @ModifyArg(method = "tryHit(Lnet/minecraft/world/entity/player/Player;Lnet/minecraft/world/entity/LivingEntity;Lnet/elementary/races/talents/TalentSpell;)Z", at = @At(value = "INVOKE", target = "Lnet/elementary/races/talents/OrcTalentEffects;effect(Lnet/minecraft/world/entity/LivingEntity;Lnet/minecraft/world/effect/MobEffect;II)Z", ordinal = 1), index = 3)
  private static int oathfall$doomSlowness(int level) {
    return 1;
  }
}

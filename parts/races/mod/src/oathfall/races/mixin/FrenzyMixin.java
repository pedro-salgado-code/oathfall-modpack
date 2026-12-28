package oathfall.races.mixin;

import net.elementary.races.subraces.OrcSubraceAbilities;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyArg;

/** Blood Frenzy costs health, so it stays above the free war cry: Strength III. Effect levels count from 0, so 1 is level II. */
@Mixin(value = OrcSubraceAbilities.class, remap = false)
public class FrenzyMixin {
  @ModifyArg(method = "cast", at = @At(value = "INVOKE", target = "Lnet/elementary/races/subraces/OrcSubraceAbilities;effect(Lnet/elementary/races/subraces/OrcSubraceAbilities$Active;Lnet/minecraft/world/effect/MobEffect;II)V", ordinal = 0), index = 3)
  private static int oathfall$frenzy(int level) {
    return 2;
  }
}

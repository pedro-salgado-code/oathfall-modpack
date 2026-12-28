package oathfall.races.mixin;

import net.elementary.races.talents.HumanTalentAbility;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** The three final human powers have fixed numbers. Last Breath itself is in the settings. */
@Mixin(value = HumanTalentAbility.class, remap = false)
public class HumanMixin {
  private static final HumanTalentAbility oathfall$PIONEER = new HumanTalentAbility("pioneer_breath", 7, 7, "speed", 12, false);
  private static final HumanTalentAbility oathfall$UNYIELDING = new HumanTalentAbility("unyielding_breath", 5, 5, "resistance", 12, false);
  private static final HumanTalentAbility oathfall$SHARED = new HumanTalentAbility("shared_breath", 5, 5, "regeneration", 10, true);

  @Inject(method = "resolve", at = @At("HEAD"), cancellable = true)
  private static void oathfall$finals(String id, double hearts, int seconds, CallbackInfoReturnable<HumanTalentAbility> result) {
    switch (id) {
      case "pioneer_breath" -> result.setReturnValue(oathfall$PIONEER);
      case "unyielding_breath" -> result.setReturnValue(oathfall$UNYIELDING);
      case "shared_breath" -> result.setReturnValue(oathfall$SHARED);
      default -> {}
    }
  }
}

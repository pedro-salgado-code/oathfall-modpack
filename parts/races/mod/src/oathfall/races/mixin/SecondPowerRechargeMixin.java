package oathfall.races.mixin;

import net.elementary.races.subraces.SubraceAbilities;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.Constant;
import org.spongepowered.asm.mixin.injection.ModifyConstant;

/** The second powers of evolved races recharge in half the time: 45 to 120 seconds. */
@Mixin(value = SubraceAbilities.class, remap = false)
public class SecondPowerRechargeMixin {
  @ModifyConstant(method = "<clinit>", constant = {
      @Constant(intValue = 1800), @Constant(intValue = 2400), @Constant(intValue = 3600), @Constant(intValue = 4800)}, require = 20)
  private static int oathfall$half(int ticks) {
    return ticks / 2;
  }
}

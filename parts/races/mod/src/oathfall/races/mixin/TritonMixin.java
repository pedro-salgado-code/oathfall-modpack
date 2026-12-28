package oathfall.races.mixin;

import net.elementary.races.talents.TalentSpell;
import net.elementary.races.talents.TritonTalentEffects;
import net.minecraft.world.entity.player.Player;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.Redirect;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** The dashes also work on land, where most fights are. Ocean Carapace still only dashes in water. */
@Mixin(value = TritonTalentEffects.class, remap = false)
public class TritonMixin {
  private static final String IN_WATER = "Lnet/minecraft/world/entity/player/Player;m_20069_()Z";
  private static final double LAND_LIFT = 0.3;

  @Redirect(method = "cast", at = @At(value = "INVOKE", target = IN_WATER, ordinal = 0))
  private static boolean oathfall$castAnywhere(Player inWater, Player player, TalentSpell spell) {
    return true;
  }

  @Redirect(method = "cast", at = @At(value = "INVOKE", target = IN_WATER, ordinal = 1))
  private static boolean oathfall$dashAnywhere(Player inWater, Player player, TalentSpell spell) {
    return player.m_20069_() || !spell.id().equals("ocean_carapace");
  }

  /** Without a small lift, the ground stops the dash after two steps. */
  @Inject(method = "cast", at = @At("RETURN"))
  private static void oathfall$lift(Player player, TalentSpell spell, CallbackInfoReturnable<Boolean> cast) {
    if (cast.getReturnValue() && player.m_20096_() && !player.m_20069_() && !spell.id().equals("ocean_carapace")) {
      player.m_20256_(player.m_20184_().m_82520_(0, LAND_LIFT, 0));
    }
  }

  @Redirect(method = "tick", at = @At(value = "INVOKE", target = IN_WATER))
  private static boolean oathfall$chargeAnywhere(Player player) {
    return true;
  }
}

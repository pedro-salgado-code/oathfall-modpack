package oathfall.races.mixin;

import net.elementary.races.client.HudState;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.world.effect.MobEffect;
import oathfall.races.Blocked;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/** Shows a power as ready in the same cases in which ActivateMixin lets it start. */
@Mixin(value = HudState.class, remap = false)
public class HudStateMixin {
  @Redirect(method = "condition", at = @At(value = "INVOKE", target = "Lnet/minecraft/client/player/LocalPlayer;m_20069_()Z", ordinal = 0))
  private static boolean oathfall$tritonOnLand(LocalPlayer player) {
    return true;
  }

  @Redirect(method = "condition", at = @At(value = "INVOKE", target = "Lnet/minecraft/client/player/LocalPlayer;m_21023_(Lnet/minecraft/world/effect/MobEffect;)Z"), require = 2)
  private static boolean oathfall$weakerEffectIsFine(LocalPlayer player, MobEffect effect) {
    return Blocked.byEffect(player, effect);
  }
}

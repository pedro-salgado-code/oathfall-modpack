package oathfall.races.mixin;

import net.elementary.races.RaceAbilities;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.entity.player.Player;
import oathfall.races.Blocked;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyArg;
import org.spongepowered.asm.mixin.injection.Redirect;

/** What stops a power from starting. HudStateMixin shows the same on the player's screen. */
@Mixin(value = RaceAbilities.class, remap = false)
public class ActivateMixin {
  @Redirect(method = "activate", at = @At(value = "INVOKE", target = "Lnet/minecraft/world/entity/player/Player;m_20069_()Z"))
  private static boolean oathfall$tritonOnLand(Player player) {
    return true;
  }

  @Redirect(method = "activate", at = @At(value = "INVOKE", target = "Lnet/minecraft/world/entity/player/Player;m_21023_(Lnet/minecraft/world/effect/MobEffect;)Z"), require = 2)
  private static boolean oathfall$weakerEffectIsFine(Player player, MobEffect effect) {
    return Blocked.byEffect(player, effect);
  }

  /** Pioneer's Breath: Speed II. */
  @ModifyArg(method = "activate", at = @At(value = "INVOKE", target = "Lnet/minecraft/world/effect/MobEffectInstance;<init>(Lnet/minecraft/world/effect/MobEffect;II)V", ordinal = 1), index = 2)
  private static int oathfall$pioneerSpeed(int level) {
    return 1;
  }
}

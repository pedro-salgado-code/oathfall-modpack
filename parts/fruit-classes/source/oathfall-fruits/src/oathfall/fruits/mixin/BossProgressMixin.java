package oathfall.fruits.mixin;

import net.minecraft.server.level.ServerPlayer;
import oathfall.fruits.Growth;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import spmovesets.spmovesets.movesets.progression.AbilityProgress;

/**
 * Moves come from beating different bosses (oathfall_fruits.js), not from uses and orbs. The bar in the abilities menu
 * shows the bosses beaten towards the next move, and nothing can be unlocked by hand.
 */
@Mixin(value = AbilityProgress.class, remap = false)
public class BossProgressMixin {
  @Inject(method = "getXp", at = @At("HEAD"), cancellable = true)
  private static void oathfall$bosses(ServerPlayer player, CallbackInfoReturnable<Integer> xp) {
    xp.setReturnValue(Growth.towardsNextMove(player));
  }

  @Inject(method = "xpRequired(Ljava/lang/String;I)I", at = @At("HEAD"), cancellable = true)
  private static void oathfall$needed(String fruit, int tier, CallbackInfoReturnable<Integer> xp) {
    xp.setReturnValue(Growth.BOSSES_PER_MOVE);
  }

  @Inject(method = "orbOnly", at = @At("HEAD"), cancellable = true)
  private static void oathfall$noOrbs(String fruit, int tier, CallbackInfoReturnable<Boolean> only) {
    only.setReturnValue(false);
  }

  @Inject(method = "canGainXp", at = @At("HEAD"), cancellable = true)
  private static void oathfall$noUses(ServerPlayer player, CallbackInfoReturnable<Boolean> gains) {
    gains.setReturnValue(false);
  }

  @Inject(method = "tryUnlock", at = @At("HEAD"), cancellable = true)
  private static void oathfall$never(ServerPlayer player, CallbackInfoReturnable<AbilityProgress.UnlockResult> result) {
    result.setReturnValue(AbilityProgress.UnlockResult.XP_INCOMPLETE);
  }
}

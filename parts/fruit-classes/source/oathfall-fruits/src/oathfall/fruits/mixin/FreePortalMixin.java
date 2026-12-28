package oathfall.fruits.mixin;

import net.minecraft.world.entity.player.Player;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** The boss portals ask for keys that only the Survival world mode hands out, so here they open for free. */
@Mixin(targets = "spmovesets.spmovesets.survival.world.realm.RealmPortals", remap = false)
public class FreePortalMixin {
  @Inject(method = "countKeys", at = @At("HEAD"), cancellable = true)
  private static void count(Player player, CallbackInfoReturnable<Integer> answer) {
    answer.setReturnValue(99);
  }

  @Inject(method = "takeKeys", at = @At("HEAD"), cancellable = true)
  private static void take(Player player, int n, CallbackInfo call) {
    call.cancel();
  }
}

package oathfall.fruits.mixin;

import oathfall.fruits.TreeScreen;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import spmovesets.spmovesets.movesets.progression.ClientAbilityMenuHandler;

/** The mod's own tree only showed which moves are unlocked. Ours shows that too, so it opens in its place. */
@Mixin(value = ClientAbilityMenuHandler.class, remap = false)
public class OneTreeMixin {
  @Inject(method = "onSync", at = @At("HEAD"), cancellable = true)
  private static void oathfall$ourTree(boolean open, CallbackInfo ci) {
    if (open) TreeScreen.open();
    ci.cancel();
  }
}

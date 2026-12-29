package oathfall.fruits.mixin;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import spmovesets.spmovesets.movesets.manual.client.ManualClient;
import spmovesets.spmovesets.survival.client.SurvivalManualClient;

/** The Survival Manual that older worlds handed out opens the same book. */
@Mixin(value = SurvivalManualClient.class, remap = false)
public class OldBookMixin {
  @Inject(method = "open", at = @At("HEAD"), cancellable = true)
  private static void oathfall$same(CallbackInfo ci) {
    ManualClient.open();
    ci.cancel();
  }
}

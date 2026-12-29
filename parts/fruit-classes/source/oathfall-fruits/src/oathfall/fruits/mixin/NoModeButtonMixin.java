package oathfall.fruits.mixin;

import net.minecraftforge.client.event.ScreenEvent;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import spmovesets.spmovesets.survival.client.CreateWorldModeButton;

/** The world mode is always the same (ServerModeMixin), so the button to choose it is not shown. */
@Mixin(value = CreateWorldModeButton.class, remap = false)
public class NoModeButtonMixin {
  @Inject(method = "onInit", at = @At("HEAD"), cancellable = true)
  private static void oathfall$none(ScreenEvent.Init.Post event, CallbackInfo ci) {
    ci.cancel();
  }
}

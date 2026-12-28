package oathfall.speed.mixin;

import com.seibel.distanthorizons.core.jar.EPlatform;
import com.seibel.distanthorizons.core.render.renderer.LodRenderer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * Distant Horizons 3.5.0 has no program for its extra effects (clouds, beacons) on a Mac, but still tries to draw them.
 * That fails and switches the whole far land off. Macs now skip the effects, as if "Enable Generic Rendering" was off.
 */
@Mixin(value = LodRenderer.class, remap = false)
public class SkipEffectsOnMacMixin {
  @Inject(method = "renderGenericObjects", at = @At("HEAD"), cancellable = true)
  private void oathfall$skipOnMac(CallbackInfo info) {
    if (EPlatform.get() == EPlatform.MACOS) info.cancel();
  }
}

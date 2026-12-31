package oathfall.fruits.mixin;

import net.elementary.races.client.HudRenderer;
import net.minecraft.client.gui.GuiGraphics;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** The mod's own race icon and messages sat behind the fruit's move column. RaceColumn shows both instead. */
@Mixin(value = HudRenderer.class, remap = false)
public class RaceHudMixin {
  @Inject(method = "render(Lnet/minecraft/client/gui/GuiGraphics;)V", at = @At("HEAD"), cancellable = true)
  private static void oathfall$none(GuiGraphics gui, CallbackInfo ci) {
    ci.cancel();
  }
}

package oathfall.fruits.mixin;

import net.combatroll.client.gui.HudRenderHelper;
import net.minecraft.client.gui.GuiGraphics;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(value = HudRenderHelper.class, remap = false)
public class RollHudOffMixin {
  @Inject(method = "render", at = @At("HEAD"), cancellable = true)
  private static void oathfall$none(GuiGraphics context, float tickDelta, CallbackInfo ci) {
    ci.cancel();
  }
}

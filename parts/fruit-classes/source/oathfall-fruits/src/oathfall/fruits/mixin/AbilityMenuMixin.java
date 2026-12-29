package oathfall.fruits.mixin;

import java.util.Map;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.Redirect;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import spmovesets.spmovesets.movesets.progression.AbilityMenuScreen;

/** No orb and no unlock button in the abilities menu: a move comes by itself with its boss (BossProgressMixin). */
@Mixin(value = AbilityMenuScreen.class, remap = false)
public class AbilityMenuMixin {
  @Redirect(method = {"renderBar", "renderTooltips"}, at = @At(value = "INVOKE", target = "Ljava/util/Map;get(Ljava/lang/Object;)Ljava/lang/Object;"))
  private Object oathfall$noOrb(Map<?, ?> orbs, Object fruit) {
    return null;
  }

  @Redirect(method = "renderBar", at = @At(value = "INVOKE", target = "Lspmovesets/spmovesets/movesets/ui/MenuFx;drawSlot(Lnet/minecraft/client/gui/GuiGraphics;IIIZI)V"))
  private void oathfall$noSlot(GuiGraphics gg, int x, int y, int size, boolean lit, int color) {}

  @Redirect(method = "renderBar", at = @At(value = "INVOKE", target = "Lspmovesets/spmovesets/movesets/ui/MenuFx;drawButton(Lnet/minecraft/client/gui/GuiGraphics;Lnet/minecraft/client/gui/Font;IIIILjava/lang/String;ZZZZIF)V"))
  private void oathfall$noButton(GuiGraphics gg, Font font, int x, int y, int w, int h, String text, boolean hover, boolean on, boolean glow, boolean flat, int color, float time) {}

  @Inject(method = "check", at = @At("HEAD"), cancellable = true)
  private void oathfall$noCheck(GuiGraphics gg, int x, int y, boolean ok, CallbackInfo ci) {
    ci.cancel();
  }
}

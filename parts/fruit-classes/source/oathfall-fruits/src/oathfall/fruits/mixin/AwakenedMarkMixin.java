package oathfall.fruits.mixin;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import oathfall.fruits.AwakenedMark;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Coerce;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import spmovesets.spmovesets.movesets.HUD.AbilityHUD;

@Mixin(value = AbilityHUD.class, remap = false)
public class AwakenedMarkMixin {
  @Inject(method = "renderAbilitySlot", at = @At("TAIL"))
  private void oathfall$mark(GuiGraphics graphics, String icon, String key, int move, int x, int y, int color, @Coerce Object fx, float partial, CallbackInfo ci) {
    AwakenedMark.draw(graphics, Minecraft.getInstance().player, move, x, y);
  }
}

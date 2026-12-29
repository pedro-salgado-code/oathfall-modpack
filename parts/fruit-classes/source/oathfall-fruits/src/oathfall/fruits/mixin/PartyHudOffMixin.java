package oathfall.fruits.mixin;

import net.minecraft.client.gui.GuiGraphics;
import net.minecraftforge.client.gui.overlay.ForgeGui;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import spmovesets.spmovesets.party.PartyHUD;

/** The pack already draws the health of friends. */
@Mixin(value = PartyHUD.class, remap = false)
public class PartyHudOffMixin {
  @Inject(method = "render", at = @At("HEAD"), cancellable = true)
  private void oathfall$none(ForgeGui gui, GuiGraphics graphics, float partial, int width, int height, CallbackInfo ci) {
    ci.cancel();
  }
}

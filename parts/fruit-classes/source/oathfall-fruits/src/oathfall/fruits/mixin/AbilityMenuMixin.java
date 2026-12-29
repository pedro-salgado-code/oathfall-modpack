package oathfall.fruits.mixin;

import java.util.List;
import java.util.Map;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.Redirect;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import spmovesets.spmovesets.movesets.progression.AbilityMenuScreen;
import spmovesets.spmovesets.movesets.progression.FruitAbilityRegistry;

/**
 * The abilities menu without orb and unlock button, because a move comes by itself with its boss (BossProgressMixin), and
 * with the whole explanation next to the mouse when it does not fit on the card.
 */
@Mixin(value = AbilityMenuScreen.class, remap = false)
public abstract class AbilityMenuMixin {
  @Shadow private int hovered;
  @Shadow private float descMax;
  @Shadow private List<FruitAbilityRegistry.Ability> abilities;
  @Shadow private boolean known(int star) { throw new AssertionError(); }
  @Shadow private boolean isPassive(int star) { throw new AssertionError(); }
  @Shadow private FruitAbilityRegistry.Passive passiveAt(int star) { throw new AssertionError(); }

  @Inject(method = "renderTooltips", at = @At("HEAD"))
  private void oathfall$explain(GuiGraphics gg, int x, int y, CallbackInfo ci) {
    boolean passive = hovered >= 0 && isPassive(hovered);
    if (descMax <= 0 || !passive && (hovered < 1 || hovered > abilities.size() || !known(hovered))) return;
    String text = passive ? passiveAt(hovered).description() : abilities.get(hovered - 1).description();
    Font font = Minecraft.getInstance().font;
    gg.renderTooltip(font, font.split(Component.translatable(text), 250), x, y);
  }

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

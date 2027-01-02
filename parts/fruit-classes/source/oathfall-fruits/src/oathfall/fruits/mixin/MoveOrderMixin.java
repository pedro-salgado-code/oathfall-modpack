package oathfall.fruits.mixin;

import net.minecraft.client.gui.GuiGraphics;
import net.puffish.skillsmod.client.data.ClientCategoryData;
import net.puffish.skillsmod.client.gui.SkillsScreen;
import oathfall.fruits.TreeScreen;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Numbers the moves in the tree of a fruit and marks the next one. */
@Mixin(value = SkillsScreen.class, remap = false)
public class MoveOrderMixin {
  @Inject(method = "drawContentWithCategory", at = @At("TAIL"))
  private void oathfall$order(GuiGraphics gg, double mouseX, double mouseY, ClientCategoryData tree, CallbackInfo ci) {
    TreeScreen.drawOrder(gg, tree);
  }
}

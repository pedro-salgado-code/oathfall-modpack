package oathfall.questbook.mixin;

import dev.ftb.mods.ftblibrary.ui.Panel;
import dev.ftb.mods.ftblibrary.ui.Theme;
import dev.ftb.mods.ftblibrary.ui.Widget;
import dev.ftb.mods.ftbquests.client.gui.quests.ChapterPanel;
import dev.ftb.mods.ftbquests.client.gui.quests.QuestScreen;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Constant;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.ModifyConstant;
import org.spongepowered.asm.mixin.injection.Redirect;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Draws the list of acts at about 60% of the normal size: every row is laid out smaller and its drawing is scaled to fit. */
@Mixin(value = ChapterPanel.class, remap = false)
public abstract class SmallSidebarMixin extends Panel {
  private SmallSidebarMixin(Panel parent) {
    super(parent);
  }

  /** Whole screen pixels per letter pixel keep the text sharp; under 2 it is too small to read. */
  private static float oathfall$scale() {
    double gui = Minecraft.m_91087_().m_91268_().m_85449_();
    return (float) Math.min(1, Math.max(2, Math.round(gui * 0.6)) / gui);
  }

  private static int oathfall$small(int size) {
    return (int) Math.ceil(size * oathfall$scale());
  }

  @Inject(method = "addWidgets", at = @At("TAIL"))
  private void oathfall$lowerRows(CallbackInfo ci) {
    for (Widget row : widgets) row.setHeight(oathfall$small(row.height));
  }

  @ModifyConstant(method = "alignWidgets", constant = @Constant(intValue = 100))
  private int oathfall$smallestWidth(int width) {
    return oathfall$small(width);
  }

  @Redirect(method = "alignWidgets", at = @At(value = "INVOKE",
      target = "Ldev/ftb/mods/ftbquests/client/gui/quests/ChapterPanel$ListButton;getActualWidth(Ldev/ftb/mods/ftbquests/client/gui/quests/QuestScreen;)I"))
  private int oathfall$rowWidth(ChapterPanel.ListButton row, QuestScreen screen) {
    return oathfall$small(row.getActualWidth(screen));
  }

  @Override
  public void drawWidget(GuiGraphics graphics, Theme theme, Widget row, int x, int y, int w, int h) {
    float scale = oathfall$scale();
    var pose = graphics.m_280168_();
    pose.m_85836_();
    pose.m_252880_(row.getX(), row.getY(), 0);
    pose.m_85841_(scale, scale, 1);
    row.draw(graphics, theme, 0, 0, Math.round(row.width / scale), Math.round(row.height / scale));
    pose.m_85849_();
  }
}

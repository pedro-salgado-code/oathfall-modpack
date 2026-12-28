package oathfall.questbook.mixin;

import dev.ftb.mods.ftblibrary.icon.Icon;
import dev.ftb.mods.ftblibrary.ui.Theme;
import dev.ftb.mods.ftbquests.client.ClientQuestFile;
import dev.ftb.mods.ftbquests.client.gui.quests.ChapterPanel;
import dev.ftb.mods.ftbquests.client.gui.quests.QuestScreen;
import dev.ftb.mods.ftbquests.quest.Chapter;
import dev.ftb.mods.ftbquests.quest.ChapterGroup;
import dev.ftb.mods.ftbquests.quest.theme.property.ThemeProperties;
import java.util.List;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** A closed act shows the red reward mark of the tabs inside it, which would otherwise be out of sight. */
@Mixin(value = ChapterPanel.ChapterGroupButton.class, remap = false)
public class RewardOnClosedActMixin {
  @Shadow @Final public ChapterGroup group;
  @Shadow @Final public List<Chapter> visibleChapters;

  private boolean oathfall$hidesReward() {
    var team = ClientQuestFile.INSTANCE.selfTeamData;
    var player = Minecraft.m_91087_().f_91074_.m_20148_();
    return group.isGuiCollapsed() && visibleChapters.stream().anyMatch(c -> team.hasUnclaimedRewards(player, c));
  }

  @Inject(method = "draw", at = @At("TAIL"))
  private void oathfall$drawMark(GuiGraphics graphics, Theme theme, int x, int y, int w, int h, CallbackInfo ci) {
    if (oathfall$hidesReward()) ((Icon) ThemeProperties.ALERT_ICON.get()).draw(graphics, x + w - 12, y + 5, 8, 8);
  }

  @Inject(method = "getActualWidth", at = @At("RETURN"), cancellable = true)
  private void oathfall$roomForMark(QuestScreen screen, CallbackInfoReturnable<Integer> width) {
    if (oathfall$hidesReward()) width.setReturnValue(width.getReturnValue() + 12);
  }
}

package oathfall.questbook.mixin;

import dev.ftb.mods.ftbquests.quest.BaseQuestFile;
import dev.ftb.mods.ftbquests.quest.ChapterGroup;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Acts start closed. FTB Quests makes the groups anew each time you join a world and keeps what you open until then. */
@Mixin(value = ChapterGroup.class, remap = false)
public class ClosedActsMixin {
  @Shadow private boolean guiCollapsed;

  @Inject(method = "<init>(JLdev/ftb/mods/ftbquests/quest/BaseQuestFile;)V", at = @At("TAIL"))
  private void oathfall$startClosed(long id, BaseQuestFile file, CallbackInfo ci) {
    guiCollapsed = true;
  }
}

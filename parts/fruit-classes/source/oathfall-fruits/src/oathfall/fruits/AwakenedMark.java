package oathfall.fruits;

import java.util.Locale;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.world.entity.player.Player;
import spmovesets.spmovesets.movesets.energy.ClientEnergyData;
import spmovesets.spmovesets.movesets.progression.FruitAbilityRegistry;

/** One gold gem in the corner of a move in the move column for each time it awakened. */
public class AwakenedMark {
  private static final int SLOT = 29, GOLD = 0xFFFFC94A, SHINE = 0xFFFFF3C4, EDGE = 0xFF2A1A05;

  public static void draw(GuiGraphics graphics, Player player, int move, int x, int y) {
    if (player == null || ClientEnergyData.fruitType == null) return;
    int all = FruitAbilityRegistry.maxTier(ClientEnergyData.fruitType.toLowerCase(Locale.ROOT));
    int level = all == 0 ? 0 : Growth.level(FruitPower.shownAwakenings(player), move, all);
    for (int i = 0; i < level; i++) {
      int left = x + SLOT - 9 - i * 7, top = y + SLOT - 9;
      graphics.fill(left + 1, top - 1, left + 5, top + 7, EDGE);
      graphics.fill(left - 1, top + 1, left + 7, top + 5, EDGE);
      graphics.fill(left + 2, top, left + 4, top + 6, GOLD);
      graphics.fill(left, top + 2, left + 6, top + 4, GOLD);
      graphics.fill(left + 1, top + 1, left + 5, top + 5, GOLD);
      graphics.fill(left + 2, top + 1, left + 3, top + 3, SHINE);
    }
  }
}

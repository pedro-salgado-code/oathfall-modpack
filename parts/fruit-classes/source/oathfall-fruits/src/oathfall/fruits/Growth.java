package oathfall.fruits;

import net.minecraft.world.entity.player.Player;

/** How a fruit grows. The rule itself runs in oathfall_fruits.js; the numbers here must be the same as there. */
public class Growth {
  public static final int START_MOVES = 2;
  public static final int BOSSES_PER_MOVE = 2;

  /** Different bosses beaten since the last new move. */
  public static int towardsNextMove(Player player) {
    String beaten = player.getPersistentData().getCompound("KubeJSPersistentData").getString("fruit_bosses");
    return beaten.isEmpty() ? 0 : beaten.split(" ").length % BOSSES_PER_MOVE;
  }

  /** Different bosses to beat before this move is yours. */
  static int bossesFor(int move) {
    return Math.max(0, move - START_MOVES) * BOSSES_PER_MOVE;
  }
}

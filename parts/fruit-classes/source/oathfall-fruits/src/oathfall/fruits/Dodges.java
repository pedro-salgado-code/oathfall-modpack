package oathfall.fruits;

import net.combatroll.api.EntityAttributes_CombatRoll;
import net.combatroll.api.EntityAttributes_CombatRoll.Type;
import net.combatroll.api.event.Event;
import net.combatroll.api.event.ServerSideRollEvents;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import spmovesets.spmovesets.config.ConfigManager;

/**
 * The Combat Roll is off, and what gear did for it goes to the fruit's dodge: extra rolls are extra charges, a faster
 * recharge brings charges back sooner, and what happens on a roll (Ember Step) happens on a dodge.
 */
public class Dodges {
  /** The most the mod can show and send. */
  private static final int MOST = 5;

  public static int charges(Player player) {
    int own = ConfigManager.dodgeCharges();
    if (player == null) return own;
    return Math.max(1, Math.min(MOST, own + (int) EntityAttributes_CombatRoll.getAttributeValue(player, Type.COUNT) - 1));
  }

  public static int rechargeTicks(Player player) {
    int own = ConfigManager.dodgeRechargeTicks();
    return player == null ? own : (int) Math.round(own * 20 / EntityAttributes_CombatRoll.getAttributeValue(player, Type.RECHARGE));
  }

  public static void dodged(ServerPlayer player, Vec3 direction) {
    Mastery.dodged(player);
    ((Event.Proxy<ServerSideRollEvents.PlayerStartRolling>) ServerSideRollEvents.PLAYER_START_ROLLING).handlers
        .forEach(handler -> handler.onPlayerStartedRolling(player, direction));
  }
}

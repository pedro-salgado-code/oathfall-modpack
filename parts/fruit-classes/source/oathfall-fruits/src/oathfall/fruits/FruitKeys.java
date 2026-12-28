package oathfall.fruits;

import com.mojang.blaze3d.platform.InputConstants;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/**
 * Keys that collide with the fruit's keys are moved, once per start. A key is only moved while it is still on
 * the default that collides, so a player's own choice is kept.
 */
@Mod.EventBusSubscriber(modid = "oathfall_fruits", value = Dist.CLIENT)
public class FruitKeys {
  private static final String[][] MOVES = { // key, from, to
    {"key.spmovesets.charge_energy", "g", "i"},           // G opens the accessories
    {"key.spmovesets.menu", "u", "backslash"},            // U is also the waypoint list
    {"key.cataclysm.ability", "x", "h"},                  // X switches the fruit on
    {"key.monsterexpansion.roll", "x", "h"},
    {"key.monsterexpansion.arborix_jump", "x", "h"},
    {"key.saintsdragons.toggle_melee", "x", "h"},
    {"key.legendary_monsters.fiery_boots_ability", "x", "h"},
    {"key.saintsdragons.flex", "4", "unknown"},           // 4 is a fruit move
    {"zume.zoom", "z", "semicolon"},                      // Z locks on to a target
  };
  private static boolean done;

  @SubscribeEvent
  public static void onTick(TickEvent.ClientTickEvent event) {
    Minecraft game = Minecraft.getInstance();
    if (done || game.player == null) return;
    done = true;
    boolean moved = false;
    for (KeyMapping key : game.options.keyMappings) {
      for (String[] move : MOVES) {
        if (key.getName().equals(move[0]) && key.saveString().equals("key.keyboard." + move[1])) {
          key.setKey(InputConstants.getKey("key.keyboard." + move[2]));
          moved = true;
        }
      }
    }
    if (moved) {
      KeyMapping.resetMapping();
      game.options.save();
    }
  }
}

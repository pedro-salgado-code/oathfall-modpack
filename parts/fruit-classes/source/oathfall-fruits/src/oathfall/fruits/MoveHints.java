package oathfall.fruits;

import java.util.Locale;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import spmovesets.spmovesets.events.activar_fruta.ClientFruitData;
import spmovesets.spmovesets.movesets.energy.ClientEnergyData;
import spmovesets.spmovesets.movesets.lockon.client.ClientLockOnData;

/** When a move key goes down, one line above the hotbar says how the move works: press, hold, or press again. */
@Mod.EventBusSubscriber(modid = "oathfall_fruits", value = Dist.CLIENT)
public class MoveHints {
  private static final boolean[] wasDown = new boolean[8];
  private static final KeyMapping[] keys = new KeyMapping[8];

  @SubscribeEvent
  public static void onTick(TickEvent.ClientTickEvent event) {
    Minecraft game = Minecraft.getInstance();
    if (event.phase != TickEvent.Phase.END || game.player == null || game.screen != null) return;
    if (keys[1] == null) {
      for (KeyMapping key : game.options.keyMappings) {
        for (int i = 1; i <= 7; i++) if (key.getName().equals("key.spmovesets.ability_" + i)) keys[i] = key;
      }
    }
    for (int i = 1; i <= 7; i++) {
      boolean down = keys[i] != null && keys[i].isDown();
      if (down && !wasDown[i] && ClientFruitData.isActive()) show(game, String.valueOf(ClientEnergyData.fruitType).toLowerCase(Locale.ROOT), i);
      wasDown[i] = down;
    }
  }

  private static void show(Minecraft game, String fruit, int move) {
    String key = "oathfall_fruits.hint." + fruit + "." + move;
    MutableComponent line = Component.translatable(key);
    if (line.getString().equals(key)) return;
    if (!ClientLockOnData.locked()) line.append(Component.translatable("oathfall_fruits.lock", Component.keybind("key.spmovesets.lock_on")));
    game.player.displayClientMessage(line, true);
  }
}

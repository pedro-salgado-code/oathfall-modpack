package oathfall.fruits;

import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import net.minecraft.ChatFormatting;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.resources.language.I18n;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.util.FormattedCharSequence;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.RenderGuiEvent;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import spmovesets.spmovesets.ModEffects;
import spmovesets.spmovesets.movesets.Elementos.Vita.Ab1.ClientGoblinData;
import spmovesets.spmovesets.movesets.energy.ClientEnergyData;

/** When a move key goes down, a line above the hotbar says how the move works. It stays while the key is held,
 * and stops after a few uses of that move, until the game is started again. */
@Mod.EventBusSubscriber(modid = "oathfall_fruits", value = Dist.CLIENT)
public class MoveHints {
  private static final byte TITAN = 5;   // GoblinHud
  private static final int TICKS = 90, TIMES = 5, WIDTH = 230, ABOVE_BOTTOM = 86;
  private static List<FormattedCharSequence> lines = List.of();
  private static int shown, until;
  private static final Map<String, Integer> told = new HashMap<>();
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
      if (down && !wasDown[i]) show(game, moves(game, i), i);
      wasDown[i] = down;
    }
  }

  /** The fruit, or the demon or titan whose moves are on these keys right now. */
  private static String moves(Minecraft game, int move) {
    String fruit = String.valueOf(ClientEnergyData.fruitType).toLowerCase(Locale.ROOT);
    if (fruit.equals("goddy") && game.player.hasEffect(ModEffects.DEMON_MODE.get())) return "goddy_demon";
    if (fruit.equals("vita") && ClientGoblinData.mode == TITAN && move >= 2 && move <= 4) return "vita_titan";
    return fruit;
  }

  private static void show(Minecraft game, String fruit, int move) {
    String key = "oathfall_fruits.hint." + fruit + "." + move, text = I18n.get(key);
    if (text.equals(key) || told.merge(key, 1, Integer::sum) > TIMES) return;
    int name = text.indexOf(':') + 1;
    MutableComponent line = Component.literal(text.substring(0, name)).withStyle(ChatFormatting.YELLOW)
        .append(Component.literal(text.substring(name)).withStyle(ChatFormatting.WHITE));
    lines = game.font.split(line, WIDTH);
    shown = move;
    until = game.player.tickCount + TICKS;
  }

  /** Drawn here and not as an action bar message, because the mod's own messages ("1 charges left") replace those at once. */
  @SubscribeEvent
  public static void onDraw(RenderGuiEvent.Post event) {
    Minecraft game = Minecraft.getInstance();
    if (lines.isEmpty() || game.player == null || game.screen != null || game.options.hideGui) return;
    int left = until - game.player.tickCount;
    if (left > TICKS || left <= 0 && !wasDown[shown]) {
      lines = List.of();
      return;
    }
    GuiGraphics gg = event.getGuiGraphics();
    int middle = gg.guiWidth() / 2, y = gg.guiHeight() - ABOVE_BOTTOM - lines.size() * 10;
    int half = lines.stream().mapToInt(game.font::width).max().orElse(0) / 2 + 4;
    gg.fill(middle - half, y - 3, middle + half, y + lines.size() * 10 + 1, 0xA0000000);
    for (FormattedCharSequence line : lines) {
      gg.drawCenteredString(game.font, line, middle, y, 0xFFFFFFFF);
      y += 10;
    }
  }
}

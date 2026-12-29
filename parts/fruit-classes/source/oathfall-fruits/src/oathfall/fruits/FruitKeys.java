package oathfall.fruits;

import com.mojang.blaze3d.platform.InputConstants;
import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Arrays;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.settings.IKeyConflictContext;
import net.minecraftforge.client.settings.KeyModifier;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.loading.FMLPaths;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import spmovesets.spmovesets.events.activar_fruta.ClientFruitData;
import spmovesets.spmovesets.movesets.HUD.AbilityHUD;
import spmovesets.spmovesets.movesets.energy.ClientEnergyData;

/**
 * Makes sure that one key press does one thing. keys.txt is made by balance/keybindings.py: which key an action has,
 * when it works (KeyWhen) and which keys it had in earlier versions. A game folder that still has an earlier key gets the
 * new one, once for each LAYOUT; a key the player chose stays.
 */
@Mod.EventBusSubscriber(modid = "oathfall_fruits", value = Dist.CLIENT)
public class FruitKeys {
  private static final Logger LOG = LoggerFactory.getLogger("fruit keys");
  /** Raise it when keybindings.py moves a key that players already have. */
  private static final String LAYOUT = "2";
  private static boolean done;

  /** Is this number key a move right now? Until the move is earned, and while the fruit is off, it is a hotbar key. */
  static boolean isMove(int number) {
    return ClientFruitData.isActive() && owned(number);
  }

  static boolean owned(int number) {
    return AbilityHUD.unlocked(String.valueOf(ClientEnergyData.fruitType).toLowerCase(Locale.ROOT) + "_ab" + number);
  }

  /** The two actions of one number key. In a menu the numbers always belong to the hotbar, to move items. */
  private record NumberKey(int number, boolean move) implements IKeyConflictContext {
    @Override
    public boolean isActive() {
      return move ? isMove(number) : Minecraft.getInstance().screen != null || !isMove(number);
    }

    @Override
    public boolean conflicts(IKeyConflictContext other) {
      return !(other instanceof NumberKey key && key.number == number && key.move != move);
    }
  }

  @SubscribeEvent
  public static void onTick(TickEvent.ClientTickEvent event) {
    Minecraft game = Minecraft.getInstance();
    if (done || game.screen == null && game.player == null) return;
    done = true;
    Map<String, KeyMapping> keys = new HashMap<>();
    for (KeyMapping key : game.options.keyMappings) keys.put(key.getName(), key);
    Path marker = FMLPaths.CONFIGDIR.get().resolve("oathfall_keys.txt");
    try {
      boolean move = !Files.exists(marker) || !Files.readString(marker).trim().equals(LAYOUT);
      try (BufferedReader rows = new BufferedReader(new InputStreamReader(FruitKeys.class.getResourceAsStream("/oathfall_fruits/keys.txt"), StandardCharsets.UTF_8))) {
        for (String row; (row = rows.readLine()) != null; ) {
          String[] parts = row.split(" ");
          KeyMapping key = keys.get(parts[0]);
          if (key == null) continue;
          if (!parts[2].equals("-")) key.setKeyConflictContext(KeyWhen.valueOf(parts[2]));
          if (move && Arrays.asList(parts[3].split(",")).contains(now(key))) {
            key.setKeyModifierAndCode(KeyModifier.NONE, InputConstants.getKey("key.keyboard." + parts[1]));
          }
        }
      }
      if (move) {
        KeyMapping.resetMapping();
        game.options.save();
        Files.writeString(marker, LAYOUT);
      }
    } catch (IOException e) {
      LOG.error("The keys could not be set up", e);
    }
    for (int i = 1; i <= 7; i++) {
      keys.get("key.spmovesets.ability_" + i).setKeyConflictContext(new NumberKey(i, true));
      keys.get("key.hotbar." + i).setKeyConflictContext(new NumberKey(i, false));
    }
    report(List.of(game.options.keyMappings));
  }

  /** The key as keys.txt writes it: "x", or "c:ALT". */
  private static String now(KeyMapping key) {
    String modifier = key.getKeyModifier() == KeyModifier.NONE ? "" : ":" + key.getKeyModifier().name();
    return key.saveString().replace("key.keyboard.", "") + modifier;
  }

  /** Every pair that can still answer one press together, without JEI's, which only work over its own lists. parts/verify reads these lines. */
  private static void report(List<KeyMapping> keys) {
    for (int a = 0; a < keys.size(); a++) {
      for (int b = a + 1; b < keys.size(); b++) {
        KeyMapping one = keys.get(a), two = keys.get(b);
        if (one.isUnbound() || one.getName().startsWith("key.jei.") || two.getName().startsWith("key.jei.")) continue;
        if (one.getKeyModifier() == two.getKeyModifier() && one.getKey().equals(two.getKey()) && one.same(two)) {
          LOG.info("Shared key {}: {} {}", now(one), one.getName(), two.getName());
        }
      }
    }
  }
}

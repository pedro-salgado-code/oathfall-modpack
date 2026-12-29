package oathfall.fruits;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.event.entity.player.ItemTooltipEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import spmovesets.spmovesets.Spmovesets;
import spmovesets.spmovesets.items.FruitItem;

/** Says what a fruit is before it is eaten: its kind and the names of its moves, as the mod itself calls them. */
@Mod.EventBusSubscriber(modid = "oathfall_fruits", value = Dist.CLIENT)
public class FruitTooltip {
  /** What each is, as in oathfall_fruits.js. */
  private static final Map<String, String> KINDS = Map.ofEntries(Map.entry("nowy", "Frost"), Map.entry("pyro", "Fire"),
      Map.entry("lectro", "Lightning"), Map.entry("nebu", "Mist"), Map.entry("zyra", "Brawler"), Map.entry("atsu", "Gravity"),
      Map.entry("ope", "Space surgeon"), Map.entry("sonna", "Rhythm blades"), Map.entry("nita", "Stars"), Map.entry("vita", "Nature summoner"),
      Map.entry("fryda", "Film speedster"), Map.entry("goddy", "Light spears"), Map.entry("darky", "Shadow summoner"));
  private static final Map<String, List<Component>> MOVES = new HashMap<>();

  @SubscribeEvent
  public static void show(ItemTooltipEvent event) {
    if (!(event.getItemStack().getItem() instanceof FruitItem item)) return;
    String fruit = item.element().name().toLowerCase(Locale.ROOT);
    List<Component> lines = event.getToolTip();
    int at = Math.min(1, lines.size());
    List<Component> ours = new ArrayList<>();
    ours.add(Component.literal(KINDS.getOrDefault(fruit, "")).withStyle(ChatFormatting.GOLD));
    List<Component> moves = MOVES.computeIfAbsent(fruit, FruitTooltip::moves);
    for (int i = 0; i < moves.size(); i++) {
      ours.add(Component.literal((i + 1) + "  ").append(moves.get(i)).withStyle(i < 2 ? ChatFormatting.WHITE : ChatFormatting.DARK_GRAY));
    }
    ours.add(Component.literal("Eat it to make it yours. The other fruits you carry wither.").withStyle(ChatFormatting.GRAY));
    lines.addAll(at, ours);
  }

  private static List<Component> moves(String fruit) {
    List<Component> names = new ArrayList<>();
    for (int i = 1; i <= 7; i++) {
      try (InputStream in = Spmovesets.class.getResourceAsStream("/data/spmovesets/advancements/" + fruit + "_ab" + i + ".json")) {
        if (in == null) break;
        JsonObject title = JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject()
            .getAsJsonObject("display").getAsJsonObject("title");
        names.add(Component.translatable(title.get("translate").getAsString()));
      } catch (IOException | RuntimeException e) {
        break;
      }
    }
    return names;
  }
}

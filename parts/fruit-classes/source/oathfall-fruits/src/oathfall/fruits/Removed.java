package oathfall.fruits;

import com.google.gson.Gson;
import java.io.IOException;
import java.io.InputStreamReader;
import java.util.Set;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.registries.ForgeRegistries;

/** The gear that this version takes away, for mages or a worse copy of another weapon: never in loot, never sold. What a player already has stays. */
public class Removed {
  private static final Set<String> IDS = read();

  private static Set<String> read() {
    try (var in = new InputStreamReader(Removed.class.getResourceAsStream("/oathfall_fruits/removed.json"))) {
      return Set.of(new Gson().fromJson(in, String[].class));
    } catch (IOException e) {
      throw new IllegalStateException("Cannot read the list of removed gear", e);
    }
  }

  public static boolean is(ItemStack stack) {
    return is(stack.getItem());
  }

  static boolean is(Item item) {
    ResourceLocation id = ForgeRegistries.ITEMS.getKey(item);
    return id != null && IDS.contains(id.toString());
  }
}

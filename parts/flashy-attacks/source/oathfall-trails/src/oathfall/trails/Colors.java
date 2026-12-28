package oathfall.trails;

import com.google.gson.*;
import java.util.*;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.resources.*;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.enchantment.*;
import net.minecraftforge.registries.ForgeRegistries;

/** assets/oathfall_trails/colors.json: a bright and a deep color for a weapon or an enchantment. The enchantment wins. */
final class Colors implements ResourceManagerReloadListener {
    record Pair(int bright, int deep) {}
    private static final Pair PLAIN = new Pair(0xFFFFFF, 0x9FB4D0), ENCHANTED = new Pair(0xF0E4FF, 0x9A6BFF);
    private static Map<String, Pair> weapons = Map.of(), enchantments = Map.of();

    @Override public void onResourceManagerReload(ResourceManager files) {
        files.getResource(new ResourceLocation("oathfall_trails", "colors.json")).ifPresent(r -> {
            try (var in = r.openAsReader()) {
                JsonObject o = JsonParser.parseReader(in).getAsJsonObject();
                weapons = read(o.getAsJsonObject("weapons"));
                enchantments = read(o.getAsJsonObject("enchantments"));
            } catch (Exception e) {
                com.mojang.logging.LogUtils.getLogger().error("Trail colors could not be read", e);
            }
        });
    }

    private static Map<String, Pair> read(JsonObject o) {
        Map<String, Pair> m = new HashMap<>();
        o.entrySet().forEach(e -> { JsonArray a = e.getValue().getAsJsonArray(); m.put(e.getKey(), new Pair(Integer.parseInt(a.get(0).getAsString(), 16), Integer.parseInt(a.get(1).getAsString(), 16))); });
        return m;
    }

    static Pair of(ItemStack stack) {
        Set<Enchantment> on = EnchantmentHelper.getEnchantments(stack).keySet();
        for (Enchantment e : on) {
            Pair p = enchantments.get(String.valueOf(ForgeRegistries.ENCHANTMENTS.getKey(e)));
            if (p != null) return p;
        }
        Pair p = weapons.get(String.valueOf(ForgeRegistries.ITEMS.getKey(stack.getItem())));
        return p != null ? p : on.isEmpty() ? PLAIN : ENCHANTED;
    }
}

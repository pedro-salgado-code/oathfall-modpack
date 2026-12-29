package oathfall.fruits;

import com.google.gson.Gson;
import com.google.gson.reflect.TypeToken;
import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.Map;
import java.util.UUID;
import net.minecraft.network.chat.contents.TranslatableContents;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.AttributeModifier.Operation;
import net.minecraft.world.item.ArmorItem;
import net.minecraftforge.event.ItemAttributeModifierEvent;
import net.minecraftforge.event.entity.player.ItemTooltipEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.registries.ForgeRegistries;

/**
 * One end-game armor set per fruit. The items belong to other mods (Tars Endgame Armor, Epic Paladins): this only gives them their stats,
 * from armor.json, written by gear/gen.py. The powers of the Tars sets are off, see TarsPowersOffMixin.
 */
@Mod.EventBusSubscriber(modid = "oathfall_fruits")
public class FruitArmor {
  /** Stats in "set" replace the item's own, those in "power" come on top as a share. */
  record Piece(Map<String, Double> set, Map<String, Double> power) {}

  private static final Map<String, Piece> PIECES = read();
  /** True while the player's own game draws the ornaments that float around a worn Tars set. */
  private static boolean drawing;

  private static Map<String, Piece> read() {
    try (var in = new InputStreamReader(FruitArmor.class.getResourceAsStream("/oathfall_fruits/armor.json"), StandardCharsets.UTF_8)) {
      return new Gson().fromJson(in, new TypeToken<Map<String, Piece>>() {}.getType());
    } catch (IOException e) {
      throw new IllegalStateException("armor.json", e);
    }
  }

  @SubscribeEvent
  public static void stats(ItemAttributeModifierEvent event) {
    if (!(event.getItemStack().getItem() instanceof ArmorItem armor) || event.getSlotType() != armor.getEquipmentSlot()) return;
    String id = ForgeRegistries.ITEMS.getKey(armor).toString();
    Piece piece = PIECES.get(id);
    if (piece == null) return;
    UUID key = UUID.nameUUIDFromBytes(id.getBytes(StandardCharsets.UTF_8));
    piece.set.forEach((name, amount) -> {
      event.removeAttribute(attribute(name));
      event.addModifier(attribute(name), new AttributeModifier(key, "Fruit armor", amount, Operation.ADDITION));
    });
    piece.power.forEach((name, amount) -> event.addModifier(attribute(name), new AttributeModifier(key, "Fruit armor", amount, Operation.MULTIPLY_BASE)));
  }

  private static Attribute attribute(String name) {
    Attribute attribute = ForgeRegistries.ATTRIBUTES.getValue(new ResourceLocation(name));
    if (attribute == null) throw new IllegalStateException("There is no attribute " + name);
    return attribute;
  }

  /** The Tars pieces describe powers that are off. */
  static void trim(ItemTooltipEvent event) {
    event.getToolTip().removeIf(line -> line.getContents() instanceof TranslatableContents text && text.getKey().startsWith("tooltip.tarsendgamearmor."));
  }

  public static void drawing(boolean now) {
    drawing = now;
  }

  /** In single player the server asks too, at the same moment, and must hear no. */
  public static boolean onlyDrawing(LivingEntity wearer) {
    return drawing && wearer.level().isClientSide();
  }
}

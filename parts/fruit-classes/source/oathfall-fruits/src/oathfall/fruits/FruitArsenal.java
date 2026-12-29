package oathfall.fruits;

import com.google.common.collect.ImmutableMultimap;
import com.google.common.collect.Multimap;
import com.google.gson.Gson;
import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.UUID;
import net.fabric_extras.ranged_weapon.api.CustomBow;
import net.fabric_extras.ranged_weapon.api.RangedConfig;
import net.minecraft.ChatFormatting;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.AttributeModifier.Operation;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.item.CreativeModeTabs;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.item.SwordItem;
import net.minecraft.world.item.Tiers;
import net.minecraft.world.item.crafting.Ingredient;
import net.minecraftforge.event.BuildCreativeModeTabContentsEvent;
import net.minecraftforge.event.entity.player.ItemTooltipEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegisterEvent;
import top.theillusivec4.curios.api.SlotContext;
import top.theillusivec4.curios.api.type.capability.ICurioItem;

/** End-game weapons, bows, rings and necklaces that strengthen one fruit or a few. The list is gear.json, written by gear/gen.py. */
@Mod.EventBusSubscriber(modid = "oathfall_fruits", bus = Mod.EventBusSubscriber.Bus.MOD)
public class FruitArsenal {
  record Entry(String id, String kind, float damage, float speed, Map<String, Double> power) {}

  private static final Map<ResourceLocation, Item> ITEMS = new LinkedHashMap<>();

  @SubscribeEvent
  public static void register(RegisterEvent event) {
    if (!event.getRegistryKey().equals(Registries.ITEM)) return;
    for (Entry entry : read()) {
      ResourceLocation id = new ResourceLocation("oathfall_fruits", entry.id);
      Item item = make(entry);
      ITEMS.put(id, item);
      event.register(Registries.ITEM, id, () -> item);
    }
  }

  @SubscribeEvent
  public static void tab(BuildCreativeModeTabContentsEvent event) {
    if (event.getTabKey().equals(CreativeModeTabs.COMBAT)) ITEMS.values().forEach(event::accept);
  }

  private static Entry[] read() {
    try (var in = new InputStreamReader(FruitArsenal.class.getResourceAsStream("/oathfall_fruits/gear.json"), StandardCharsets.UTF_8)) {
      return new Gson().fromJson(in, Entry[].class);
    } catch (IOException e) {
      throw new IllegalStateException("gear.json", e);
    }
  }

  private static Item make(Entry entry) {
    Item.Properties properties = new Item.Properties().fireResistant().rarity(Rarity.EPIC);
    return switch (entry.kind) {
      case "blade" -> new Blade(entry, properties);
      case "bow" -> bow(entry, properties);
      case "ring", "necklace" -> new Jewel(entry, properties.stacksTo(1));
      case "heart" -> new Item(properties.stacksTo(16));
      default -> throw new IllegalArgumentException(entry.id + " is a " + entry.kind);
    };
  }

  /** The pull time and arrow speed of the Arsenal's longbows. */
  private static Item bow(Entry entry, Item.Properties properties) {
    RangedConfig config = new RangedConfig(entry.damage, 0.5F, 0.75F);
    for (var power : entry.power.entrySet()) config = config.withAttribute(new ResourceLocation(power.getKey()), Operation.MULTIPLY_BASE, power.getValue());
    return new CustomBow(properties.durability(Tiers.NETHERITE.getUses()), config, () -> Ingredient.of(Items.NETHERITE_INGOT));
  }

  private static void addPower(ImmutableMultimap.Builder<Attribute, AttributeModifier> to, Entry entry, UUID id) {
    entry.power.forEach((name, amount) -> {
      Attribute attribute = ForgeRegistries.ATTRIBUTES.getValue(new ResourceLocation(name));
      if (attribute == null) throw new IllegalStateException("There is no attribute " + name);
      to.put(attribute, new AttributeModifier(id, "Fruit gear", amount, Operation.MULTIPLY_BASE));
    });
  }

  private static class Blade extends SwordItem {
    private static final UUID POWER = UUID.fromString("0f2c5b8e-6d0a-4c55-9a4e-1d5f7b3a9c21");
    private final Entry entry;
    /** Made on first use: attributes are registered after items. */
    private Multimap<Attribute, AttributeModifier> modifiers;

    Blade(Entry entry, Properties properties) {
      super(Tiers.NETHERITE, 0, entry.speed, properties);
      this.entry = entry;
    }

    @Override
    public float getDamage() {
      return entry.damage;
    }

    @Override
    public Multimap<Attribute, AttributeModifier> getDefaultAttributeModifiers(EquipmentSlot slot) {
      if (slot != EquipmentSlot.MAINHAND) return ImmutableMultimap.of();
      if (modifiers == null) {
        var all = ImmutableMultimap.<Attribute, AttributeModifier>builder();
        all.put(Attributes.ATTACK_DAMAGE, new AttributeModifier(BASE_ATTACK_DAMAGE_UUID, "Weapon modifier", entry.damage, Operation.ADDITION));
        all.put(Attributes.ATTACK_SPEED, new AttributeModifier(BASE_ATTACK_SPEED_UUID, "Weapon modifier", entry.speed, Operation.ADDITION));
        addPower(all, entry, POWER);
        modifiers = all.build();
      }
      return modifiers;
    }
  }

  private static class Jewel extends Item implements ICurioItem {
    private final Entry entry;

    Jewel(Entry entry, Properties properties) {
      super(properties);
      this.entry = entry;
    }

    @Override
    public Multimap<Attribute, AttributeModifier> getAttributeModifiers(SlotContext slot, UUID id, ItemStack stack) {
      var all = ImmutableMultimap.<Attribute, AttributeModifier>builder();
      addPower(all, entry, id);
      return all.build();
    }

    @Override
    public boolean canEquipFromUse(SlotContext slot, ItemStack stack) {
      return true;
    }
  }

  /** A short line under the name, for the pieces that have one. */
  static void line(ItemTooltipEvent event) {
    if (!ITEMS.containsValue(event.getItemStack().getItem())) return;
    String key = event.getItemStack().getDescriptionId() + ".line";
    if (net.minecraft.locale.Language.getInstance().has(key))
      event.getToolTip().add(Math.min(1, event.getToolTip().size()), Component.translatable(key).withStyle(ChatFormatting.GRAY, ChatFormatting.ITALIC));
  }
}

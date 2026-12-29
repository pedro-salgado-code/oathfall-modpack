package oathfall.fruits;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.function.BiConsumer;
import net.jewelry.JewelryMod;
import net.jewelry.items.JewelryItems;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.ai.attributes.AttributeModifier.Operation;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.registries.RegisterEvent;
import net.relics_rpgs.RelicsMod;
import net.relics_rpgs.item.RelicItems;
import net.relics_rpgs.spell.RelicEffects;
import net.spell_engine.api.effect.Effects;
import net.spell_engine.rpg_series.config.AttributeModifier;
import net.spell_engine.rpg_series.config.EffectConfig;

/**
 * The jewelry and relics that were for mages are for fruits. Those with attack damage, ranged damage, attack speed or defense stay as they are.
 * A fruit item gives a larger share than a weapon one, because attack damage raises the weapon and the fruit both.
 */
final class FruitGear {
  private static final Map<String, List<String>> GEMS = Map.of(
      "topaz", List.of("pyro", "sonna", "nita", "ope"),
      "citrine", List.of("lectro", "goddy"),
      "tanzanite", List.of("nowy", "darky"),
      "aquamarine", List.of("nebu", "fryda"),
      "peridot", List.of("vita", "atsu", "zyra"));
  private static final Map<String, List<String>> SCHOOLS = Map.of(
      "fire", List.of("pyro", "sonna"),
      "arcane", List.of("nita", "ope"),
      "healing", List.of("goddy", "lectro"),
      "frost", List.of("nowy", "darky"),
      "water", List.of("nebu"),
      "air", List.of("fryda"),
      "earth", List.of("atsu", "zyra"),
      "nature", List.of("vita"));
  private static final List<String> ALL = List.of(FruitPower.ANY);
  private static final float GEM = 0.1F, NETHERITE = 0.2F, FIGURINE = 0.1F, LEGENDARY = 0.25F, LEGENDARY_ALL = 0.15F;

  private static boolean done;

  static void register(IEventBus bus) {
    // The first of these events comes before the other mods make their items, and after they and Oathfall Water have listed them.
    bus.addListener(EventPriority.HIGHEST, false, RegisterEvent.class, event -> {
      if (done) return;
      done = true;
      jewelry();
      figurines();
      effects();
    });
  }

  private static void jewelry() {
    Map<String, Map<String, Float>> bonuses = new LinkedHashMap<>();
    BiConsumer<String, Map<String, Float>> pair = (name, bonus) -> {
      bonuses.put("jewelry:" + name + "_ring", bonus);
      bonuses.put("jewelry:" + name + "_necklace", bonus);
    };
    GEMS.forEach((gem, fruits) -> {
      pair.accept(gem, powers(fruits, GEM));
      pair.accept("netherite_" + gem, powers(fruits, NETHERITE));
    });
    SCHOOLS.forEach((school, fruits) -> pair.accept("unique_" + school, powers(fruits, LEGENDARY)));
    pair.accept("unique_spell", powers(ALL, LEGENDARY_ALL));

    Map<String, net.jewelry.config.ItemConfig.Item> config = JewelryMod.itemConfig.value.items;
    for (JewelryItems.Entry entry : JewelryItems.all) {
      Map<String, Float> bonus = bonuses.remove(entry.id().toString());
      if (bonus == null) continue;
      config.put(entry.id().toString(), net.jewelry.config.ItemConfig.item(bonus.entrySet().stream()
          .map(b -> new net.jewelry.config.ItemConfig.AttributeModifier(b.getKey(), b.getValue(), Operation.MULTIPLY_BASE)).toList()));
    }
    missing(bonuses);
  }

  private static void figurines() {
    Map<String, List<String>> left = new LinkedHashMap<>(GEMS);
    for (RelicItems.Entry entry : RelicItems.entries) {
      List<String> fruits = left.remove(entry.id().getPath().replace("jewel_figurine_", ""));
      if (fruits != null) RelicsMod.itemConfig.value.entries.put(entry.id().toString(), new net.relics_rpgs.config.ItemConfig.Entry().withAttributes(modifiers(powers(fruits, FIGURINE))));
    }
    missing(left);
  }

  private static void effects() {
    Map<String, Map<String, Float>> bonuses = new LinkedHashMap<>();
    bonuses.put("lesser_spell_power", powers(ALL, 0.2F));
    bonuses.put("lesser_spell_haste", rush(0.1F));
    bonuses.put("lesser_spell_crit_chance", powers(ALL, 0.25F));
    bonuses.put("lesser_spell_crit_damage", powers(ALL, 0.25F));
    bonuses.put("lesser_arcane_fire", powers(GEMS.get("topaz"), 0.35F));
    bonuses.put("lesser_frost_healing", powers(List.of("nowy", "darky", "goddy", "lectro"), 0.35F));
    bonuses.put("medium_spell_power", powers(ALL, 0.4F));
    bonuses.put("medium_spell_haste", rush(0.2F));
    SCHOOLS.forEach((school, fruits) -> bonuses.put("medium_" + school + "_power", powers(fruits, 0.5F)));
    bonuses.put("greater_spell_trance", powers(ALL, 0.05F));
    bonuses.put("superior_spell_power", powers(ALL, 0.4F));

    Map<String, EffectConfig> config = RelicsMod.effectConfig.value.effects;
    for (Effects.Entry entry : RelicEffects.entries) {
      Map<String, Float> bonus = bonuses.remove(entry.id.getPath());
      if (bonus != null) config.put(entry.id.toString(), new EffectConfig(modifiers(bonus)));
    }
    missing(bonuses);
  }

  private static Map<String, Float> powers(List<String> fruits, float share) {
    Map<String, Float> powers = new LinkedHashMap<>();
    fruits.forEach(fruit -> powers.put(FruitPower.id(fruit), share));
    return powers;
  }

  /** In place of spell haste, which fruits have nothing like: the same share of fruit power and of speed. */
  private static Map<String, Float> rush(float share) {
    Map<String, Float> rush = powers(ALL, share);
    rush.put(new ResourceLocation("generic.movement_speed").toString(), share);
    return rush;
  }

  private static List<AttributeModifier> modifiers(Map<String, Float> bonuses) {
    List<AttributeModifier> modifiers = new ArrayList<>();
    bonuses.forEach((id, share) -> modifiers.add(new AttributeModifier(id, share, Operation.MULTIPLY_BASE)));
    return modifiers;
  }

  private static void missing(Map<String, ?> left) {
    if (!left.isEmpty()) OathfallFruits.LOG.warn("No such mage item or effect to turn into a fruit one: {}", left.keySet());
  }
}

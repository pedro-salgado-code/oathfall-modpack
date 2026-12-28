package oathfall.water;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import net.jewelry.JewelryMod;
import net.jewelry.items.Gems;
import net.jewelry.items.JewelryItems;
import net.jewelry.village.JewelryVillagers;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.effect.MobEffectCategory;
import net.minecraft.world.entity.ai.attributes.AttributeModifier.Operation;
import net.minecraft.world.entity.npc.VillagerTrades.ItemListing;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.item.trading.MerchantOffer;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.village.VillagerTradesEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;
import net.minecraftforge.registries.RegisterEvent;
import net.relics_rpgs.RelicsMod;
import net.relics_rpgs.item.RelicItems;
import net.relics_rpgs.spell.CustomStatusEffect;
import net.relics_rpgs.spell.RelicEffects;
import net.spell_engine.api.effect.Effects;
import net.spell_engine.api.spell.container.SpellContainers;
import net.spell_engine.rpg_series.config.EffectConfig;
import net.spell_power.api.SpellPowerMechanics;

/**
 * Jewelry and relics for water, wind, earth and nature spell power, which Jewelry and Relics do not have. The items join the lists
 * of those two mods, so the mods themselves register them and put them in their creative tabs.
 */
@Mod("oathfall_water")
public class OathfallWater {
  private static final String CRITICAL_CHANCE = SpellPowerMechanics.CRITICAL_CHANCE.id.toString(), CRITICAL_DAMAGE = SpellPowerMechanics.CRITICAL_DAMAGE.id.toString(), HASTE = SpellPowerMechanics.HASTE.id.toString();
  private static final List<JewelryItems.Entry> RINGS = new ArrayList<>(), NECKLACES = new ArrayList<>();

  /** A gem serves two schools, like topaz does for arcane and fire. */
  private enum Gem {
    AQUAMARINE("Aquamarine Dolphin Figurine", "water", "air"),
    PERIDOT("Peridot Frog Figurine", "earth", "nature");

    final String figurine;
    final List<String> schools;
    Gem(String figurine, String... schools) { this.figurine = figurine; this.schools = List.of(schools); }
  }

  /** The legendary pair and the orb of one school. The extras are the ones that the arcane, healing, fire and frost pairs have. */
  private enum School {
    WATER("Water", 0x2FC0D2, Map.of(CRITICAL_CHANCE, 0.03F, HASTE, 0.03F)),
    AIR("Air", 0xD4E3DE, Map.of(HASTE, 0.06F)),
    EARTH("Earth", 0xBD8B40, Map.of(CRITICAL_CHANCE, 0.03F, CRITICAL_DAMAGE, 0.1F)),
    NATURE("Nature", 0x43BF4B, Map.of(HASTE, 0.03F, CRITICAL_DAMAGE, 0.1F));

    final String title;
    final int color;
    final Map<String, Float> extras;
    School(String title, int color, Map<String, Float> extras) { this.title = title; this.color = color; this.extras = extras; }
  }

  public OathfallWater() {
    // Not in the constructor: mods are built at the same time, and by the first of these events both lists are complete.
    FMLJavaModLoadingContext.get().getModEventBus().addListener(EventPriority.HIGHEST, false, RegisterEvent.class, event -> { if (RINGS.isEmpty()) addItems(); });
    MinecraftForge.EVENT_BUS.addListener(OathfallWater::jewelerTrades);
  }

  private static void addItems() {
    for (Gem gem : Gem.values()) {
      String name = gem.name().toLowerCase(Locale.ROOT);
      Gems.gem(new ResourceLocation("jewelry", name));
      RINGS.add(jewel(name + "_ring", Rarity.UNCOMMON, 2, bonuses(gem, 0.04F)));
      NECKLACES.add(jewel(name + "_necklace", Rarity.UNCOMMON, 2, bonuses(gem, 0.04F)));
      jewel("netherite_" + name + "_ring", Rarity.UNCOMMON, 3, bonuses(gem, 0.08F));
      jewel("netherite_" + name + "_necklace", Rarity.UNCOMMON, 3, bonuses(gem, 0.08F));
      relic(new RelicItems.Entry(1, "jewel_figurine_" + name, gem.figurine))
          .config(new net.relics_rpgs.config.ItemConfig.Entry().withAttributes(gem.schools.stream().map(school -> relicBonus(school, 0.05F)).toList()));
    }
    for (School school : School.values()) {
      String name = school.name().toLowerCase(Locale.ROOT);
      Map<String, Float> bonuses = new LinkedHashMap<>();
      bonuses.put("spell_power:" + name, 0.08F);
      bonuses.putAll(school.extras);
      jewel("unique_" + name + "_ring", Rarity.RARE, 4, bonuses);
      jewel("unique_" + name + "_necklace", Rarity.RARE, 4, bonuses);
      relic(new RelicItems.Entry(2, "medium_proc_" + name + "_power", school.title + " Orb"))
          .spell(SpellContainers.forRelic(new ResourceLocation("relics_rpgs", "medium_use_" + name + "_power")));
      ResourceLocation effect = new ResourceLocation("relics_rpgs", "medium_" + name + "_power");
      RelicsMod.effectConfig.value.effects.remove(effect.toString());
      RelicEffects.entries.add(new Effects.Entry(effect, school.title + " Power", "Increases spell power.",
          new CustomStatusEffect(MobEffectCategory.BENEFICIAL, school.color), new EffectConfig(List.of(relicBonus(name, 0.2F)))));
    }
  }

  private static Map<String, Float> bonuses(Gem gem, float power) {
    Map<String, Float> bonuses = new LinkedHashMap<>();
    for (String school : gem.schools) bonuses.put("spell_power:" + school, power);
    return bonuses;
  }

  /** Forgets the numbers in the settings file first. A file written by an older version of this mod would win over the ones here. */
  private static JewelryItems.Entry jewel(String name, Rarity rarity, int tier, Map<String, Float> bonuses) {
    ResourceLocation id = new ResourceLocation("jewelry", name);
    JewelryMod.itemConfig.value.items.remove(id.toString());
    return JewelryItems.add(id, rarity, tier == 4, net.jewelry.config.ItemConfig.item(bonuses.entrySet().stream()
        .map(b -> new net.jewelry.config.ItemConfig.AttributeModifier(b.getKey(), b.getValue(), Operation.MULTIPLY_BASE)).toList())).setTier(tier);
  }

  private static RelicItems.Entry relic(RelicItems.Entry entry) {
    RelicsMod.itemConfig.value.entries.remove(entry.id().toString());
    return RelicItems.add(entry);
  }

  private static net.spell_engine.rpg_series.config.AttributeModifier relicBonus(String school, float value) {
    return new net.spell_engine.rpg_series.config.AttributeModifier("spell_power:" + school, value, Operation.MULTIPLY_BASE);
  }

  /** The same prices as the jeweler's other gem rings and necklaces. */
  private static void jewelerTrades(VillagerTradesEvent event) {
    if (event.getType() != JewelryVillagers.JEWELER_PROFESSION) return;
    for (JewelryItems.Entry ring : RINGS) event.getTrades().get(4).add(sell(ring.item(), 35, 5));
    for (JewelryItems.Entry necklace : NECKLACES) event.getTrades().get(5).add(sell(necklace.item(), 45, 3));
  }

  private static ItemListing sell(Item item, int emeralds, int uses) {
    return (villager, random) -> new MerchantOffer(new ItemStack(Items.EMERALD, emeralds), new ItemStack(item), uses, 15, 0.05F);
  }
}

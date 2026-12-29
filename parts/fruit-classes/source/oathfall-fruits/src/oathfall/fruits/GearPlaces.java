package oathfall.fruits;

import com.google.common.collect.LinkedHashMultimap;
import com.google.common.collect.Multimap;
import com.google.gson.Gson;
import com.google.gson.reflect.TypeToken;
import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import net.minecraft.nbt.Tag;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.AttributeModifier.Operation;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.event.ItemAttributeModifierEvent;
import net.minecraftforge.registries.ForgeRegistries;
import net.spell_engine.api.item.ItemAttributeModifiers;

/**
 * Every armor and weapon has a place: an act, a main weapon and the fruits it helps. gear_places.json (from places/gen.py) says what
 * each one gets on top of its mod's own numbers. The event has to run after Attribute Modify, so mods.toml loads us after it.
 */
public class GearPlaces {
  private record Bonus(Attribute attribute, Operation how, double amount, UUID id) {}

  /** Stats that only class spells used. */
  private static final Set<String> SPELL_STATS = Set.of("more_rpg_classes:rage_modifier", "more_rpg_classes:arcane_fuse_modifier", "spell_power:arcane", "spell_power:fire",
      "spell_power:frost", "spell_power:healing", "spell_power:lightning", "spell_power:soul", "spell_power:water", "spell_power:air", "spell_power:earth", "spell_power:nature");

  private static Map<Item, Map<EquipmentSlot, List<Bonus>>> places;

  /** Read at the first use, when every mod has registered its items and stats. */
  private static synchronized Map<Item, Map<EquipmentSlot, List<Bonus>>> places() {
    if (places != null) return places;
    Map<String, Map<String, List<List<Object>>>> file;
    try (var in = new InputStreamReader(GearPlaces.class.getResourceAsStream("/oathfall_fruits/gear_places.json"), StandardCharsets.UTF_8)) {
      file = new Gson().fromJson(in, new TypeToken<Map<String, Map<String, List<List<Object>>>>>() {}.getType());
    } catch (IOException e) {
      throw new IllegalStateException("Cannot read the places of the gear", e);
    }
    Map<Item, Map<EquipmentSlot, List<Bonus>>> read = new HashMap<>();
    file.forEach((id, slots) -> {
      ResourceLocation item = new ResourceLocation(id);
      if (!ForgeRegistries.ITEMS.containsKey(item)) {
        OathfallFruits.LOG.warn("No item {} for its place", id);
        return;
      }
      Map<EquipmentSlot, List<Bonus>> bySlot = new HashMap<>();
      slots.forEach((slot, bonuses) -> bySlot.put(EquipmentSlot.byName(slot), bonuses.stream().map(row -> bonus(slot, row)).toList()));
      read.put(ForgeRegistries.ITEMS.getValue(item), bySlot);
    });
    return places = read;
  }

  /** The id differs by slot, or four pieces of armor would count as one. */
  private static Bonus bonus(String slot, List<Object> row) {
    Attribute attribute = ForgeRegistries.ATTRIBUTES.getValue(new ResourceLocation((String) row.get(0)));
    if (attribute == null) throw new IllegalStateException("No stat " + row.get(0));
    UUID id = UUID.nameUUIDFromBytes(("oathfall place " + slot + " " + row.get(0) + " " + row.get(1)).getBytes(StandardCharsets.UTF_8));
    return new Bonus(attribute, Operation.valueOf((String) row.get(1)), (Double) row.get(2), id);
  }

  static void apply(ItemAttributeModifierEvent event) {
    ItemStack stack = event.getItemStack();
    // Dungeon Difficulty writes the numbers of looted gear on the item itself, ours included
    boolean written = stack.hasTag() && stack.getTag().contains("AttributeModifiers", Tag.TAG_LIST);
    Multimap<Attribute, AttributeModifier> now = LinkedHashMultimap.create(event.getModifiers());
    if (!change(now, stack.getItem(), event.getSlotType(), !written)) return;
    event.clearModifiers();
    now.forEach(event::addModifier);
  }

  private record Changed(ItemAttributeModifiers from, ItemAttributeModifiers to) {}
  private static final Map<Item, Changed> SPELL_ENGINE = new ConcurrentHashMap<>();

  /** Class gear keeps its numbers in Spell Engine, which puts them in place of what the event above says. */
  public static ItemAttributeModifiers change(Item item, ItemAttributeModifiers from) {
    if (from == null) return null;
    Changed known = SPELL_ENGINE.get(item);
    if (known != null && known.from == from) return known.to;
    ItemAttributeModifiers.Builder to = ItemAttributeModifiers.builder();
    for (EquipmentSlot slot : EquipmentSlot.values()) {
      Multimap<Attribute, AttributeModifier> now = LinkedHashMultimap.create(from.forSlot(slot));
      change(now, item, slot, true);
      now.forEach((attribute, modifier) -> to.add(attribute, modifier, ItemAttributeModifiers.Slot.forEquipmentSlot(slot)));
    }
    SPELL_ENGINE.put(item, new Changed(from, to.build()));
    return SPELL_ENGINE.get(item).to;
  }

  /** Says whether anything changed. */
  private static boolean change(Multimap<Attribute, AttributeModifier> now, Item item, EquipmentSlot slot, boolean add) {
    boolean changed = !Removed.is(item)   // old mage gear that a player still has stays as it was
        && now.keySet().removeIf(attribute -> SPELL_STATS.contains(String.valueOf(ForgeRegistries.ATTRIBUTES.getKey(attribute))));
    List<Bonus> bonuses = add ? places().getOrDefault(item, Map.of()).getOrDefault(slot, List.of()) : List.of();
    bonuses.forEach(bonus -> add(now, bonus));
    return changed || !bonuses.isEmpty();
  }

  /** Into the number that is already there, so that the tooltip shows one line. */
  private static void add(Multimap<Attribute, AttributeModifier> now, Bonus bonus) {
    AttributeModifier old = now.get(bonus.attribute).stream().filter(m -> m.getOperation() == bonus.how).findFirst().orElse(null);
    if (old != null) now.remove(bonus.attribute, old);
    now.put(bonus.attribute, old == null ? new AttributeModifier(bonus.id, "Gear place", bonus.amount, bonus.how)
        : new AttributeModifier(old.getId(), old.getName(), old.getAmount() + bonus.amount, bonus.how));
  }
}

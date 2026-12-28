package oathfall.staffs;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.item.crafting.Ingredient;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;
import net.minecraftforge.registries.RegisterEvent;
import net.spell_engine.api.spell.container.SpellContainers;
import net.spell_engine.rpg_series.item.Equipment;
import net.spell_engine.rpg_series.item.Weapon;
import net.spell_engine.rpg_series.item.Weapons;

/** Five legendary staffs of our own. The numbers of the powers are in data/oathfall_staffs/spell. */
@Mod("oathfall_staffs")
public class OathfallStaffs {
  private static final List<Weapon.Entry> ENTRIES = new ArrayList<>();
  private static boolean done;

  public OathfallStaffs() {
    FMLJavaModLoadingContext.get().getModEventBus().addListener(net.minecraftforge.eventbus.api.EventPriority.NORMAL, false, RegisterEvent.class, event -> {
      if (done || !event.getRegistryKey().equals(Registries.ITEM)) return;
      done = true;
      // LNE Wizards only makes its staffs when the mod Loot & Explore is there, so we ask for them here.
      com.lne_wizards.item.WeaponRegister.createConditionalEntries();
      // The mod's staffs get the same built-in spell choice as the netherite staff of their element.
      for (Weapon.Entry e : com.lne_wizards.item.WeaponRegister.entries) {
        String id = e.id().getPath();
        e.withSpellChoices(id.endsWith("aqua") ? "elemental_wizards_rpg:weapon/aqua_staff" : id.endsWith("wind") ? "elemental_wizards_rpg:weapon/wind_staff"
            : id.endsWith("terra") ? "elemental_wizards_rpg:weapon/terra_staff" : id.endsWith("fire") ? "wizards:weapon/fire_staff"
            : id.endsWith("frost") ? "wizards:weapon/frost_staff" : "wizards:weapon/arcane_staff");
      }
      Weapon.register(new java.util.HashMap<>(Map.of()), com.lne_wizards.item.WeaponRegister.entries, ResourceKey.create(Registries.CREATIVE_MODE_TAB, new ResourceLocation("minecraft", "combat")));
      add("leviathan_crest", "Leviathan Crest", "spell_power:water", "elemental_wizards_rpg:weapon/aqua_staff");
      add("abyssal_trident", "Abyssal Trident", "spell_power:water", "elemental_wizards_rpg:weapon/aqua_staff");
      add("stormwing", "Stormwing", "spell_power:air", "elemental_wizards_rpg:weapon/wind_staff");
      add("worldroot", "Worldroot", "spell_power:earth", "elemental_wizards_rpg:weapon/terra_staff");
      add("heartbloom", "Heartbloom", "spell_power:nature", "druids:weapon/nature_staff");
      Weapon.register(new java.util.HashMap<>(Map.of()), ENTRIES, ResourceKey.create(Registries.CREATIVE_MODE_TAB, new ResourceLocation("minecraft", "combat")));
    });
  }

  private static void add(String name, String title, String school, String choices) {
    Weapon.Entry e = Weapons.damageStaff("oathfall_staffs", name, Equipment.Tier.TIER_5, () -> Ingredient.of(Items.NETHERITE_INGOT), List.of(new ResourceLocation(school)));
    e.translatedName(title);
    e.spellContainer(SpellContainers.forMagicWeapon());
    e.withSpellChoices(choices);
    e.withAdditionalSpell("oathfall_staffs:" + name);
    e.rarity = Rarity.RARE;
    ENTRIES.add(e);
  }
}

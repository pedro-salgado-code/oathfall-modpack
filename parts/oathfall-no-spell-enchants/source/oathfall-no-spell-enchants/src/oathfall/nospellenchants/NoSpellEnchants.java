package oathfall.nospellenchants;

import java.util.stream.Stream;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.event.lifecycle.FMLLoadCompleteEvent;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;
import net.more_rpg_classes.enchantment.MRPGCEnchantments;
import net.spell_engine.api.enchantment.SpellEngineEnchantments;
import net.spell_power.api.enchantment.SpellPowerEnchantments;
import net.spell_power.internals.AmplifierEnchantment;

/**
 * Nothing offers the enchantments that only help spells. They stay registered, because one that is gone from the game also
 * vanishes from gear that has it. Magic Protection stays: it protects from magic damage.
 */
@Mod("oathfall_no_spell_enchants")
public class NoSpellEnchants {
  public NoSpellEnchants() {
    FMLJavaModLoadingContext.get().getModEventBus().addListener(NoSpellEnchants::switchOff);
  }

  /** In memory only, after the mods have read their settings files. Typhoon and Stonebloom have no such file. */
  private static void switchOff(FMLLoadCompleteEvent event) {
    Stream.<AmplifierEnchantment>of(SpellPowerEnchantments.SPELL_POWER, SpellPowerEnchantments.SUNFIRE, SpellPowerEnchantments.SOULFROST, SpellPowerEnchantments.ENERGIZE,
        SpellPowerEnchantments.HASTE, SpellPowerEnchantments.CRITICAL_CHANCE, SpellPowerEnchantments.CRITICAL_DAMAGE,
        MRPGCEnchantments.TYPHOON, MRPGCEnchantments.STONEBLOOM).forEach(enchantment -> enchantment.config().enabled = false);
    SpellEngineEnchantments.SPELL_INFINITY.config().enabled = false;
  }
}

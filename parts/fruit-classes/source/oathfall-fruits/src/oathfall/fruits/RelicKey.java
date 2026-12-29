package oathfall.fruits;

import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.event.lifecycle.FMLClientSetupEvent;
import net.spell_engine.client.SpellEngineClient;
import net.spell_engine.client.input.WrappedKeybinding.VanillaAlternative;

/** A relic is used with its own key only. Spell Engine would also take the right mouse button and the number keys, which are the fruit's. */
@Mod.EventBusSubscriber(modid = "oathfall_fruits", value = Dist.CLIENT, bus = Mod.EventBusSubscriber.Bus.MOD)
public class RelicKey {
  @SubscribeEvent
  public static void onSetup(FMLClientSetupEvent event) {
    if (!OathfallFruits.settings().spellsOff) return;
    var config = SpellEngineClient.config;
    config.spellHotbarUseKey = false;
    config.spell_hotbar_1_defer = VanillaAlternative.NONE;
  }
}

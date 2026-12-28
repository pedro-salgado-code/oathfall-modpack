package oathfall.gibs;

import fonnymunkey.gibbed.client.gib.handler.GibModelHandlers;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.event.lifecycle.FMLClientSetupEvent;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;

/** Teaches Gibbed to take apart monsters drawn with Lionfish API (L_Ender's Cataclysm). Players only. */
@Mod("oathfall_gibs")
public class OathfallGibs {
  public OathfallGibs() {
    IEventBus bus = FMLJavaModLoadingContext.get().getModEventBus();
    bus.addListener((FMLClientSetupEvent event) -> event.enqueueWork(() -> GibModelHandlers.register(new LionfishGibModelHandler())));
  }
}

package oathfall.fruits;

import com.mojang.blaze3d.platform.InputConstants;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/** Charging energy is on G by default, which opens the accessories screen in this pack. Move it to I, once per start. */
@Mod.EventBusSubscriber(modid = "oathfall_fruits", value = Dist.CLIENT)
public class ChargeKey {
  private static boolean done;

  @SubscribeEvent
  public static void onTick(TickEvent.ClientTickEvent event) {
    Minecraft game = Minecraft.getInstance();
    if (done || game.player == null) return;
    done = true;
    for (KeyMapping key : game.options.keyMappings) {
      if (key.getName().equals("key.spmovesets.charge_energy") && key.saveString().equals("key.keyboard.g")) {
        key.setKey(InputConstants.getKey("key.keyboard.i"));
        KeyMapping.resetMapping();
        game.options.save();
      }
    }
  }
}

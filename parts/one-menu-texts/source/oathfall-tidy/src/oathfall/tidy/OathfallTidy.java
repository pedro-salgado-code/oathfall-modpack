package oathfall.tidy;

import com.aetherteam.aether.AetherConfig;
import com.mojang.blaze3d.platform.InputConstants;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.ScreenEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.ModList;
import net.minecraftforge.fml.common.Mod;

/**
 * The Aether's own accessories screen shows the same slots as the Curios one, which has all of them.
 * Our settings files only reach new profiles, so this switches the second screen off in existing ones too.
 */
@Mod("oathfall_tidy")
public class OathfallTidy {
    @Mod.EventBusSubscriber(modid = "oathfall_tidy", value = Dist.CLIENT)
    public static class Client {
        private static boolean done;

        // The first screen opens after settings and keys are loaded
        @SubscribeEvent(priority = EventPriority.HIGHEST)
        public static void onFirstScreen(ScreenEvent.Init.Pre event) {
            if (done || !ModList.get().isLoaded("aether")) {
                return;
            }
            done = true;
            Aether.hideSecondMenu();
        }
    }

    private static class Aether {
        static void hideSecondMenu() {
            // This setting also stops the key from opening the screen
            if (!AetherConfig.CLIENT.disable_accessory_button.get()) {
                AetherConfig.CLIENT.disable_accessory_button.set(true);
                AetherConfig.CLIENT.disable_accessory_button.save();
            }
            Minecraft mc = Minecraft.m_91087_(); // getInstance
            for (KeyMapping key : mc.f_91066_.f_92059_) { // options.keyMappings
                if (key.m_90860_().equals("key.aether.open_accessories.desc") && !key.m_90862_()) { // getName, isUnbound
                    key.m_90848_(InputConstants.f_84822_); // setKey(UNKNOWN)
                    KeyMapping.m_90854_(); // resetMapping
                    mc.f_91066_.m_92169_(); // save
                }
            }
        }
    }
}

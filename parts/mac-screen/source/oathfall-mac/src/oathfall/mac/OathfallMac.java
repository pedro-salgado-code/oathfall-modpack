package oathfall.mac;

import net.minecraft.client.Minecraft;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.fml.DistExecutor;
import net.minecraftforge.fml.common.Mod;

@Mod("oathfall_mac")
public final class OathfallMac {
    public OathfallMac() {
        DistExecutor.safeRunWhenOn(Dist.CLIENT, () -> OathfallMac.Client::start);
    }

    static final class Client {
        static void start() {
            if (Minecraft.ON_OSX || Boolean.getBoolean("oathfall.mac")) { WhiteWorld.start(); BadShapes.on = true; }
        }
    }
}

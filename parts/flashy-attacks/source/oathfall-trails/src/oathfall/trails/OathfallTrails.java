package oathfall.trails;

import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.loading.FMLEnvironment;

/** On a server this does nothing. */
@Mod("oathfall_trails")
public final class OathfallTrails {
    public OathfallTrails() {
        if (FMLEnvironment.dist == Dist.CLIENT) Trails.start();
    }
}

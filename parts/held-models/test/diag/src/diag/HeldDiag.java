package diag;

import java.util.*;
import net.minecraft.client.Minecraft;
import net.minecraft.client.resources.model.*;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.ScreenEvent;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.fml.common.Mod;

/** Test only: once the first screen shows, says which held models of all items are the purple cube. */
@Mod("held_diag")
public class HeldDiag {
    static boolean done;

    @Mod.EventBusSubscriber(modid = "held_diag", value = Dist.CLIENT)
    public static class Client {
        @net.minecraftforge.eventbus.api.SubscribeEvent
        public static void screen(ScreenEvent.Init.Post e) {
            if (done || Minecraft.m_91087_().m_91265_() != null) return; // getOverlay: still loading
            done = true;
            ModelManager models = Minecraft.m_91087_().m_91304_();
            BakedModel cube = models.m_119409_();
            List<String> held = new ArrayList<>(), bad = new ArrayList<>(), flat = new ArrayList<>();
            for (ResourceLocation id : BuiltInRegistries.f_257033_.m_6566_()) {
                String ns = id.m_135827_(), p = id.m_135815_();
                if (models.m_119422_(new ModelResourceLocation(ns, p, "inventory")) == cube) flat.add(id.toString());
                boolean two = ns.equals("bards_rpg") && (p.contains("lute") || p.contains("lyre")) || ns.equals("forcemaster_rpg") && p.contains("knuckle");
                if (!two) continue;
                held.add(id.toString());
                if (models.m_119422_(new ModelResourceLocation(ns, p + "_model", "inventory")) == cube) bad.add(id.toString());
            }
            System.out.println("HELDDIAG held=" + held.size() + " cubes=" + bad.size() + " " + bad);
            System.out.println("HELDDIAG items whose normal model is the cube: " + flat);
        }
    }
}

package oathfall.held;

import java.util.Set;
import net.minecraft.client.Minecraft;
import net.minecraft.client.resources.model.ModelResourceLocation;
import net.minecraft.resources.ResourceLocation;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.ModelEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/**
 * Bards and Forcemaster hand the 3D models of held instruments and knuckles to Spell Engine during client setup.
 * The game loads its models at the same time and is often faster, and a model that comes too late is a purple cube.
 * This names the same models at the moment the game asks for them, so the order no longer matters.
 */
@Mod("oathfall_held_models")
public class OathfallHeldModels {
    private static final Set<String> MODS = Set.of("bards_rpg", "forcemaster_rpg");
    private static final String FOLDER = "models/item/", END = "_model.json";

    @Mod.EventBusSubscriber(modid = "oathfall_held_models", value = Dist.CLIENT, bus = Mod.EventBusSubscriber.Bus.MOD)
    public static class Client {
        @SubscribeEvent
        public static void register(ModelEvent.RegisterAdditional event) {
            // m_91087_ = getInstance, m_91098_ = getResourceManager, m_214159_ = listResources
            for (ResourceLocation file : Minecraft.m_91087_().m_91098_().m_214159_("models/item", Client::isHeldModel).keySet()) {
                String path = file.m_135815_(); // getPath
                String name = path.substring(FOLDER.length(), path.length() - ".json".length());
                event.register(new ModelResourceLocation(file.m_135827_(), name, "inventory")); // getNamespace
            }
        }

        private static boolean isHeldModel(ResourceLocation file) {
            return MODS.contains(file.m_135827_()) && file.m_135815_().endsWith(END);
        }
    }
}

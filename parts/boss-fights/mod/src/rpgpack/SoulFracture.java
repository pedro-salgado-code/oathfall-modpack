package rpgpack;

import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.entity.player.Player;
import net.minecraftforge.event.entity.living.MobEffectEvent;
import net.minecraftforge.eventbus.api.Event;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.registries.ForgeRegistries;

/**
 * The Possessed Paladin's hits stack Soul Fracture, 20% less max health each. The mod allows five
 * stacks, which leaves half a heart, so players stop at two.
 */
@Mod.EventBusSubscriber(modid = "rpgpack_balance")
public class SoulFracture {
  private static final ResourceLocation ID = new ResourceLocation("legendary_monsters", "soul_fracture");
  private static final int MAX_AMPLIFIER = 1;

  @SubscribeEvent
  public static void limit(MobEffectEvent.Applicable event) {
    MobEffectInstance effect = event.getEffectInstance();
    if (event.getEntity() instanceof Player && effect.m_19564_() > MAX_AMPLIFIER
        && ID.equals(ForgeRegistries.MOB_EFFECTS.getKey(effect.m_19544_()))) event.setResult(Event.Result.DENY);
  }
}

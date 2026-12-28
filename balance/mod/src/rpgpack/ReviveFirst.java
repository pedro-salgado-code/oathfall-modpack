package rpgpack;

import net.blay09.mods.hardcorerevival.HardcoreRevival;
import net.blay09.mods.hardcorerevival.config.HardcoreRevivalConfig;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.event.entity.player.PlayerInteractEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/**
 * Hardcore Revival stops a rescue as soon as a screen opens, and right click opens the quest book or a backpack.
 * Facing a downed player, right click only rescues; food, shields and other held-down items still work.
 */
@Mod.EventBusSubscriber(modid = "rpgpack_balance")
public class ReviveFirst {
  private static final double FACING = 0.8; // a little wider than the 0.85 of Hardcore Revival

  @SubscribeEvent(priority = EventPriority.HIGHEST)
  public static void onUse(PlayerInteractEvent.RightClickItem event) {
    Player player = event.getEntity();
    if (event.getItemStack().m_41779_() > 0 || HardcoreRevival.getRevivalData(player).isKnockedOut()) return;
    double reach = HardcoreRevivalConfig.getActive().rescueDistance;
    Vec3 eye = player.m_146892_(), look = player.m_20154_();
    for (Player other : player.m_9236_().m_45976_(Player.class, player.m_20191_().m_82400_(reach))) {
      if (other == player || !HardcoreRevival.getRevivalData(other).isKnockedOut()) continue;
      if (other.m_20191_().m_82399_().m_82546_(eye).m_82541_().m_82526_(look) < FACING) continue;
      event.setCanceled(true);
      return;
    }
  }
}

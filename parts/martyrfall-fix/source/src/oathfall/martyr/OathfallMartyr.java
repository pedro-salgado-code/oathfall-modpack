package oathfall.martyr;

import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.entity.PartEntity;
import net.minecraftforge.event.level.ExplosionEvent;
import net.minecraftforge.fml.common.Mod;

/**
 * An explosion never hits the body parts of the creature that causes it. Minecraft already spares that creature,
 * but not its parts, so Saint's Dragons' Cindervane took its own 200 damage blast on top of Martyrfall's 40.
 */
@Mod("oathfall_martyr")
public class OathfallMartyr {
  public OathfallMartyr() {
    MinecraftForge.EVENT_BUS.addListener(this::spareOwnParts);
  }

  private void spareOwnParts(ExplosionEvent.Detonate event) {
    var exploder = event.getExplosion().getExploder();
    if (exploder != null) event.getAffectedEntities().removeIf(e -> e instanceof PartEntity<?> part && part.getParent() == exploder);
  }
}

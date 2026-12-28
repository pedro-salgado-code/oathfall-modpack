package oathfall.cats;

import net.minecraft.world.entity.animal.Cat;
import net.minecraft.world.entity.player.Player;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.entity.living.LivingAttackEvent;
import net.minecraftforge.fml.common.Mod;

@Mod("oathfall_cats")
public class OathfallCats {
  public OathfallCats() {
    MinecraftForge.EVENT_BUS.addListener(OathfallCats::spareCats);
  }

  /** Cozy's own protection only covers a direct click. Spells, arrows and wide sword swings by players would still hurt. */
  private static void spareCats(LivingAttackEvent event) {
    if (event.getEntity() instanceof Cat cat && cat.m_21824_() && event.getSource().m_7639_() instanceof Player) event.setCanceled(true);
  }
}

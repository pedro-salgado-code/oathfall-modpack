package oathfall.races;

import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.entity.LivingEntity;

public final class Blocked {
  /** Forest Step and Stone Skin give level II now, so only an effect of level II or higher makes them pointless. */
  public static boolean byEffect(LivingEntity player, MobEffect effect) {
    MobEffectInstance current = player.m_21124_(effect);
    return current != null && current.m_19564_() >= 1;
  }

  private Blocked() {}
}

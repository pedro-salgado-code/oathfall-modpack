package oathfall.downed;

import net.blay09.mods.hardcorerevival.HardcoreRevival;
import net.blay09.mods.hardcorerevival.HardcoreRevivalManager;
import net.blay09.mods.hardcorerevival.config.HardcoreRevivalConfig;
import net.blay09.mods.hardcorerevival.tag.ModDamageTypeTags;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.memory.MemoryModuleType;
import net.minecraft.world.entity.player.Player;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.living.LivingAttackEvent;
import net.minecraftforge.event.entity.living.LivingChangeTargetEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.fml.common.Mod;

/**
 * Monsters leave a downed player alone until someone gets them up.
 * Hardcore Revival only says "not a valid target" to monsters that ask, and only the one that landed the last hit lets go.
 */
@Mod("oathfall_downed")
public class OathfallDowned {
  private static final double RANGE = 128;
  private static final int LET_GO_EVERY = 5; // ticks

  public OathfallDowned() {
    MinecraftForge.EVENT_BUS.addListener(EventPriority.HIGHEST, OathfallDowned::noNewTarget);
    MinecraftForge.EVENT_BUS.addListener(EventPriority.HIGHEST, OathfallDowned::noHit);
    MinecraftForge.EVENT_BUS.addListener(OathfallDowned::letGo);
  }

  public static boolean isDown(Entity entity) {
    return entity instanceof Player && !entity.m_9236_().m_5776_() && HardcoreRevival.getRevivalData(entity).isKnockedOut();
  }

  private static void noNewTarget(LivingChangeTargetEvent event) {
    if (isDown(event.getNewTarget())) event.setCanceled(true);
  }

  /** Hardcore Revival cancels the damage later, when the push, the stun and the effects of the hit still happen. */
  private static void noHit(LivingAttackEvent event) {
    Entity attacker = event.getSource().m_7639_();
    if (attacker instanceof LivingEntity && !(attacker instanceof Player) && isDown(event.getEntity()) && !endsKnockout(event.getSource()))
      event.setCanceled(true);
  }

  /** Death by timeout names the monster as its cause, and must still work. The same exceptions as in Hardcore Revival. */
  private static boolean endsKnockout(DamageSource source) {
    return source.m_276093_(HardcoreRevivalManager.NOT_RESCUED_IN_TIME) || source.m_269533_(DamageTypeTags.f_268738_)
        || source.m_269533_(ModDamageTypeTags.BYPASSES_KNOCKOUT)
        || source.m_269150_().m_203543_().map(k -> HardcoreRevivalConfig.getActive().instantDeathSources.contains(k.m_135782_().toString())).orElse(false);
  }

  private static void letGo(TickEvent.PlayerTickEvent event) {
    Player player = event.player;
    if (event.phase != TickEvent.Phase.END || player.f_19797_ % LET_GO_EVERY != 0 || !isDown(player)) return;
    for (Mob mob : player.m_9236_().m_45976_(Mob.class, player.m_20191_().m_82400_(RANGE))) {
      if (mob.m_5448_() == player) mob.m_6710_(null);
      if (mob.m_6274_().m_21874_(MemoryModuleType.f_26372_) && mob.m_6274_().m_21952_(MemoryModuleType.f_26372_).orElse(null) == player)
        mob.m_6274_().m_21936_(MemoryModuleType.f_26372_);
    }
  }
}

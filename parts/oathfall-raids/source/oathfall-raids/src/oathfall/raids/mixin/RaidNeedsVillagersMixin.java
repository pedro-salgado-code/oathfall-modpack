package oathfall.raids.mixin;

import java.util.List;
import net.minecraft.core.GlobalPos;
import net.minecraft.core.SectionPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.ai.memory.MemoryModuleType;
import net.minecraft.world.entity.npc.Villager;
import net.minecraft.world.entity.raid.Raid;
import net.minecraft.world.entity.raid.Raids;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * The game calls a place a village when a bed, bell or workstation there is marked as taken. Easy Villagers leaves
 * that mark behind when a villager is picked up, so a house without villagers got raids. Here a raid (createOrExtendRaid)
 * also needs a living villager whose bed, bell or workstation is as close as the game asks. Without one the player keeps Bad Omen.
 */
@Mixin(value = Raids.class, remap = false)
public class RaidNeedsVillagersMixin {
  private static final double VILLAGER_RANGE = 96;
  private static final List<MemoryModuleType<GlobalPos>> OWNED =
      List.of(MemoryModuleType.f_26359_, MemoryModuleType.f_26360_, MemoryModuleType.f_26362_); // home, job site, meeting point

  @Inject(method = "m_37963_", at = @At("HEAD"), cancellable = true)
  private void oathfall$onlyWhereVillagersLive(ServerPlayer player, CallbackInfoReturnable<Raid> result) {
    ServerLevel level = player.m_284548_();
    if (level.m_8832_(player.m_20183_()) != null) return; // a raid is already running here
    SectionPos here = SectionPos.m_123199_(player.m_20183_());
    for (Villager villager : level.m_45976_(Villager.class, player.m_20191_().m_82400_(VILLAGER_RANGE)))
      for (MemoryModuleType<GlobalPos> kind : OWNED) {
        GlobalPos owned = villager.m_6274_().m_21952_(kind).orElse(null);
        if (owned != null && owned.m_122640_() == level.m_46472_() && oathfall$nextTo(here, SectionPos.m_123199_(owned.m_122646_()))) return;
      }
    result.setReturnValue(null);
  }

  private static boolean oathfall$nextTo(SectionPos a, SectionPos b) {
    return Math.abs(a.m_123341_() - b.m_123341_()) <= 1 && Math.abs(a.m_123342_() - b.m_123342_()) <= 1 && Math.abs(a.m_123343_() - b.m_123343_()) <= 1;
  }
}

package oathfall.raids.mixin;

import de.maxhenkel.easyvillagers.events.VillagerEvents;
import net.minecraft.world.entity.ai.memory.MemoryModuleType;
import net.minecraft.world.entity.npc.Villager;
import net.minecraft.world.entity.player.Player;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** A villager that is picked up gives back its bed, bell and workstation, as one that dies does. */
@Mixin(value = VillagerEvents.class, remap = false)
public class PickUpMixin {
  @Inject(method = "pickUp", at = @At(value = "INVOKE", target = "Lnet/minecraft/world/entity/npc/Villager;m_146870_()V"), require = 2)
  private static void oathfall$giveBack(Villager villager, Player player, CallbackInfo info) {
    villager.m_35428_(MemoryModuleType.f_26359_); // home
    villager.m_35428_(MemoryModuleType.f_26360_); // job site
    villager.m_35428_(MemoryModuleType.f_26361_); // potential job site
    villager.m_35428_(MemoryModuleType.f_26362_); // meeting point
  }
}

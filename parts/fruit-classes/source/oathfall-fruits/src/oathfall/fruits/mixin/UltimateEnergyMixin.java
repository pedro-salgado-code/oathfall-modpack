package oathfall.fruits.mixin;

import net.minecraft.server.level.ServerPlayer;
import net.minecraftforge.event.TickEvent;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;
import spmovesets.spmovesets.movesets.energy.EnergyManager;
import spmovesets.spmovesets.movesets.ultclash.UltCastManager;

/**
 * Energy does not leak while a last move starts. The mod takes its cost only after the 1.75 seconds of the banner, and
 * at energy level 1 that leak made every last move that costs 90 fail with a full bar.
 */
@Mixin(value = EnergyManager.class, remap = false)
public class UltimateEnergyMixin {
  @Redirect(method = "onServerTick", at = @At(value = "INVOKE", target = "Lspmovesets/spmovesets/movesets/energy/EnergyManager;doesDrain(I)Z"))
  private static boolean oathfall$noLeak(int level, TickEvent.PlayerTickEvent event) {
    return EnergyManager.doesDrain(level) && !(event.player instanceof ServerPlayer player && UltCastManager.isCharging(player));
  }
}

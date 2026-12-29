package oathfall.fruits.mixin;

import net.minecraft.server.level.ServerPlayer;
import oathfall.fruits.FruitPower;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import spmovesets.spmovesets.movesets.energy.EnergyManager;

@Mixin(value = EnergyManager.class, remap = false)
public class ChargeSpeedMixin {
  @Inject(method = "getEnergyRegenMultiplier", at = @At("RETURN"), cancellable = true)
  private static void oathfall$faster(ServerPlayer player, CallbackInfoReturnable<Float> speed) {
    speed.setReturnValue((float) (speed.getReturnValue() * FruitPower.chargeSpeed(player)));
  }
}

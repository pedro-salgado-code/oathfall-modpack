package oathfall.fruits.mixin;

import net.minecraft.server.level.ServerPlayer;
import oathfall.fruits.Mastery;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.ModifyVariable;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import spmovesets.spmovesets.movesets.energy.EnergyManager;

/** Every move of every fruit pays here, so this is where talents make moves cheaper and learn that one started. */
@Mixin(value = EnergyManager.class, remap = false)
public class MoveCostMixin {
  private static final String PAY = "consumeEnergy(Lnet/minecraft/server/level/ServerPlayer;FZ)Z";
  private static final ThreadLocal<Float> BEFORE = ThreadLocal.withInitial(() -> 0F);

  @ModifyVariable(method = {PAY, "canAfford"}, at = @At("HEAD"), argsOnly = true, ordinal = 0)
  private static float oathfall$cheaper(float energy, ServerPlayer player) {
    return Mastery.cost(player, energy);
  }

  @Inject(method = PAY, at = @At("HEAD"))
  private static void oathfall$before(ServerPlayer player, float energy, boolean last, CallbackInfoReturnable<Boolean> paid) {
    BEFORE.set(EnergyManager.getEnergy(player.getUUID()));
  }

  @Inject(method = PAY, at = @At("RETURN"))
  private static void oathfall$started(ServerPlayer player, float energy, boolean last, CallbackInfoReturnable<Boolean> paid) {
    if (paid.getReturnValue()) Mastery.moveStarted(player, BEFORE.get());
  }
}

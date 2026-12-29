package oathfall.fruits.mixin;

import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.ItemStack;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import spmovesets.spmovesets.movesets.meditation.MeditationManager;

/** A Resonance Bowl is a mission reward, so failing the trial does not wear it out. It is still used up on passing. */
@Mixin(value = MeditationManager.class, remap = false)
public class MeditationMixin {
  @Inject(method = "consumeCharge", at = @At("HEAD"), cancellable = true)
  private static void oathfall$keep(ServerPlayer player, ItemStack stack, CallbackInfo ci) {
    ci.cancel();
  }
}

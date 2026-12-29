package oathfall.fruits.mixin;

import net.combatroll.internals.RollManager;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.world.entity.player.Player;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** One dodge is enough: the fruit's. The Combat Roll mod stays, because gear and our enchantments build on it (Dodges). */
@Mixin(value = RollManager.class, remap = false)
public class RollOffMixin {
  @Inject(method = "isRollAvailable", at = @At("HEAD"), cancellable = true)
  private void oathfall$never(Player player, CallbackInfoReturnable<Boolean> available) {
    available.setReturnValue(false);
  }

  @Inject(method = "tick", at = @At("HEAD"), cancellable = true)
  private void oathfall$noRecharge(LocalPlayer player, CallbackInfo ci) {
    ci.cancel();
  }
}

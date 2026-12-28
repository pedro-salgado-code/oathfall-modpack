package oathfall.fruits.mixin;

import net.minecraft.server.level.ServerPlayer;
import oathfall.fruits.OathfallFruits;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import spmovesets.spmovesets.movesets.Pasivas.ZyraPassive;

/** The same for Zyra's passive, which counts hits with an empty hand. */
@Mixin(value = ZyraPassive.class, remap = false)
public class AnyWeaponPassiveMixin {
  @Inject(method = "isUnarmed", at = @At("HEAD"), cancellable = true)
  private static void oathfall$weapons(ServerPlayer player, CallbackInfoReturnable<Boolean> cir) {
    if (OathfallFruits.isWeapon(player.getMainHandItem())) cir.setReturnValue(true);
  }
}

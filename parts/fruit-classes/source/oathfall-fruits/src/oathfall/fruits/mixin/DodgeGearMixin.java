package oathfall.fruits.mixin;

import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.phys.Vec3;
import oathfall.fruits.Dodges;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.Redirect;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import spmovesets.spmovesets.movesets.dodge.Dodge;
import spmovesets.spmovesets.movesets.dodge.DodgeManager;

/** Gear made for the Combat Roll helps the fruit's dodge instead. The server's half; ClientDodgeGearMixin draws the same. */
@Mixin(value = DodgeManager.class, remap = false)
public class DodgeGearMixin {
  @Redirect(method = "charges", at = @At(value = "INVOKE", target = "Lspmovesets/spmovesets/config/ConfigManager;dodgeCharges()I"))
  private static int oathfall$charges(ServerPlayer player) {
    return Dodges.charges(player);
  }

  @Redirect(method = "tryDodge", at = @At(value = "INVOKE", target = "Lspmovesets/spmovesets/config/ConfigManager;dodgeRechargeTicks()I"))
  private static int oathfall$recharge(ServerPlayer player, Dodge.Way way, Vec3 from, Vec3 to) {
    return Dodges.rechargeTicks(player);
  }

  @Inject(method = "tryDodge", at = @At("RETURN"))
  private static void oathfall$dodged(ServerPlayer player, Dodge.Way way, Vec3 from, Vec3 to, CallbackInfoReturnable<String> refused) {
    if (refused.getReturnValue() == null) Dodges.dodged(player, to.subtract(from));
  }
}

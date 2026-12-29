package oathfall.fruits.mixin;

import net.minecraft.client.Minecraft;
import oathfall.fruits.Dodges;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;
import spmovesets.spmovesets.movesets.dodge.client.ClientDodgeData;

@Mixin(value = ClientDodgeData.class, remap = false)
public class ClientDodgeGearMixin {
  @Redirect(method = "charges", at = @At(value = "INVOKE", target = "Lspmovesets/spmovesets/config/ConfigManager;dodgeCharges()I"))
  private static int oathfall$charges() {
    return Dodges.charges(Minecraft.getInstance().player);
  }

  @Redirect(method = {"spend", "fill"}, at = @At(value = "INVOKE", target = "Lspmovesets/spmovesets/config/ConfigManager;dodgeRechargeTicks()I"))
  private static int oathfall$recharge() {
    return Dodges.rechargeTicks(Minecraft.getInstance().player);
  }
}

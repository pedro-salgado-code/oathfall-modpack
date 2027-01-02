package oathfall.fruits.mixin;

import java.util.UUID;
import net.minecraft.server.level.ServerPlayer;
import net.minecraftforge.server.ServerLifecycleHooks;
import oathfall.fruits.FruitTree;
import oathfall.fruits.Growth;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyVariable;
import spmovesets.spmovesets.movesets.cooldowns.CooldownManager;

/** An awakened move comes back sooner, and the fruit's tree can change the wait too. */
@Mixin(value = CooldownManager.class, remap = false)
public class AwakenedWaitMixin {
  @ModifyVariable(method = "setCooldown", at = @At("HEAD"), argsOnly = true, ordinal = 1)
  private static long oathfall$sooner(long wait, UUID id, String move, long now, long sameWait) {
    var server = ServerLifecycleHooks.getCurrentServer();
    ServerPlayer player = server == null ? null : server.getPlayerList().getPlayer(id);
    return player == null ? wait : FruitTree.wait(player, move, now, Math.round(wait * Growth.wait(player, move)));
  }
}

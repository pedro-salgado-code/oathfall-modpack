package oathfall.fruits.mixin;

import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import spmovesets.spmovesets.movesets.reactions.Element;

/**
 * Eating a fruit (from a village altar) swaps yours for it. The mod would refuse a second fruit; here the script
 * that owns the fruit takes the new one, so the moves earned from bosses carry over.
 */
@Mixin(targets = "spmovesets.spmovesets.items.FruitEating", remap = false)
public class SwapOnEatingMixin {
  @Inject(method = "begin", at = @At("HEAD"), cancellable = true)
  private static void swap(ServerPlayer player, Element element, CallbackInfoReturnable<Boolean> eaten) {
    String fruit = element.name().toLowerCase(java.util.Locale.ROOT);
    if (fruit.equals(player.getPersistentData().getCompound("KubeJSPersistentData").getString("fruit"))) {
      player.sendSystemMessage(Component.literal("You already have this fruit."));
      eaten.setReturnValue(false);
      return;
    }
    player.server.getCommands().performPrefixedCommand(
        player.createCommandSourceStack().withPermission(2).withSuppressedOutput(), "fruit choose " + fruit);
    eaten.setReturnValue(true);
  }
}

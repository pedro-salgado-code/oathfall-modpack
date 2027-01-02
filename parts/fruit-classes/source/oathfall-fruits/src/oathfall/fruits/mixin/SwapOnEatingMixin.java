package oathfall.fruits.mixin;

import java.util.Locale;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import oathfall.fruits.Altar;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import spmovesets.spmovesets.movesets.awakening.FruitAwakening;
import spmovesets.spmovesets.movesets.reactions.Element;

/**
 * Eating a fruit swaps yours for it. The mod would refuse a second fruit; here it always plays its awakening
 * (the scene of the new element, 8 seconds), and the fruit changes at the end of that, see GiveFruitMixin.
 */
@Mixin(targets = "spmovesets.spmovesets.items.FruitEating", remap = false)
public class SwapOnEatingMixin {
  @Inject(method = "begin", at = @At("HEAD"), cancellable = true)
  private static void swap(ServerPlayer player, Element element, CallbackInfoReturnable<Boolean> eaten) {
    if (Altar.has(player, element.name().toLowerCase(Locale.ROOT))) {
      player.sendSystemMessage(Component.literal("You already have this fruit."));
      eaten.setReturnValue(false);
      return;
    }
    FruitAwakening.begin(player, element);
    eaten.setReturnValue(true);
  }
}

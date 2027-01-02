package oathfall.fruits.mixin;

import java.util.Locale;
import net.minecraft.server.level.ServerPlayer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import spmovesets.spmovesets.movesets.reactions.Element;

/**
 * The end of a fruit's awakening, also when a death cuts it short. The script that owns the fruit takes the new one
 * instead of the mod, so the moves earned from bosses carry over.
 */
@Mixin(targets = "spmovesets.spmovesets.movesets.awakening.FruitAwakening", remap = false)
public class GiveFruitMixin {
  @Inject(method = "grant", at = @At("HEAD"), cancellable = true)
  private static void choose(ServerPlayer player, Element element, CallbackInfo done) {
    player.server.getCommands().performPrefixedCommand(
        player.createCommandSourceStack().withPermission(2).withSuppressedOutput(), "fruit choose " + element.name().toLowerCase(Locale.ROOT));
    done.cancel();
  }
}

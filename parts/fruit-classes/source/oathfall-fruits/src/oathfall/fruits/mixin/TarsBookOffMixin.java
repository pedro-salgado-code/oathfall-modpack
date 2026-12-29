package oathfall.fruits.mixin;

import net.minecraftforge.event.entity.player.PlayerEvent;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** No handbook about the switched off set powers on the first join. */
@Mixin(targets = "de.tars.endgame.event.Willkommen", remap = false)
public class TarsBookOffMixin {
  @Inject(method = "beimAnmelden", at = @At("HEAD"), cancellable = true)
  private static void oathfall$none(PlayerEvent.PlayerLoggedInEvent event, CallbackInfo ci) {
    ci.cancel();
  }
}

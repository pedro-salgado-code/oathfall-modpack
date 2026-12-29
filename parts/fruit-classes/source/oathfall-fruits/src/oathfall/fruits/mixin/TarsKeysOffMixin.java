package oathfall.fruits.mixin;

import net.minecraftforge.client.event.RegisterKeyMappingsEvent;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** The keys of the switched off set powers (F6 and F7) stay out of the controls list. */
@Mixin(targets = "de.tars.endgame.client.ModKeyMappings", remap = false)
public class TarsKeysOffMixin {
  @Inject(method = "registrieren", at = @At("HEAD"), cancellable = true)
  private static void oathfall$none(RegisterKeyMappingsEvent event, CallbackInfo ci) {
    ci.cancel();
  }
}

package oathfall.fruits.mixin;

import net.elementary.races.client.ElementaryRacesClient;
import net.minecraft.client.Minecraft;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import spmovesets.spmovesets.client.settings.ClientSettingsScreen;

/** F9 changed the race icon that is no longer drawn. It opens the settings that move and resize both columns. */
@Mixin(value = ElementaryRacesClient.class, remap = false)
public class RaceHudSettingsMixin {
  @Inject(method = "openHud", at = @At("HEAD"), cancellable = true)
  private static void oathfall$bothColumns(CallbackInfo ci) {
    Minecraft game = Minecraft.getInstance();
    if (game.player != null) game.setScreen(new ClientSettingsScreen(game.screen));
    ci.cancel();
  }
}

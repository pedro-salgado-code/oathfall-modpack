package oathfall.music.mixin;

import circuitlord.reactivemusic.MusicPackResource;
import circuitlord.reactivemusic.RMSongpackLoader;
import java.io.InputStream;
import java.nio.file.Path;
import oathfall.music.OathfallMusic;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Puts our song list and extra songs over the ones inside Reactive Music. Songs we don't have still come from there. */
@Mixin(value = RMSongpackLoader.class, remap = false)
public class OwnSongsMixin {
  @Inject(method = "getInputStream", at = @At("HEAD"), cancellable = true)
  private static void oathfall$ourFileFirst(
      Path pack, String file, boolean embedded, CallbackInfoReturnable<MusicPackResource> result) {
    if (!embedded) return;
    InputStream ours = OathfallMusic.class.getResourceAsStream("/oathfall_music/" + file);
    if (ours == null) return;
    MusicPackResource resource = new MusicPackResource();
    resource.inputStream = ours;
    result.setReturnValue(resource);
  }
}

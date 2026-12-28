package oathfall.stable.mixin;

import net.minecraft.util.RandomSource;
import net.minecraft.world.level.Level;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/**
 * Mods use the world's random numbers while land is created on other threads. The normal generator stops the whole
 * game when two threads meet in it. Minecraft's own thread-safe one gives the same numbers and lets both pass.
 */
@Mixin(value = Level.class, remap = false)
public class SharedRandomMixin {
  @Redirect(method = "<init>", at = @At(value = "INVOKE", target = "Lnet/minecraft/util/RandomSource;m_216327_()Lnet/minecraft/util/RandomSource;"))
  private RandomSource oathfall$shared() {
    return RandomSource.m_216337_();
  }
}

package oathfall.days.mixin;

import net.minecraft.server.level.ServerLevel;
import oathfall.days.OathfallDays;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/** The game's own clock still ticks at full speed, so only the sun is slower: crops, furnaces and monsters are not. */
@Mixin(value = ServerLevel.class, remap = false)
public class SlowSunMixin {
  @Redirect(method = "m_8809_", at = @At(value = "INVOKE", target = "Lnet/minecraft/server/level/ServerLevel;m_8615_(J)V"))
  private void oathfall$moveSun(ServerLevel level, long next) {
    long now = next - 1;
    level.m_8615_(now + OathfallDays.step(now));
  }
}

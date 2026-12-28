package oathfall.days.mixin;

import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.GameRules;
import oathfall.days.OathfallDays;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/** Every second Minecraft tells players that the sun moves by itself. While OathfallDays guides it, that would make it jump. */
@Mixin(value = MinecraftServer.class, remap = false)
public class StillSunMixin {
  @Redirect(method = "m_276346_", at = @At(value = "INVOKE", target = "Lnet/minecraft/world/level/GameRules;m_46207_(Lnet/minecraft/world/level/GameRules$Key;)Z"))
  private boolean oathfall$still(GameRules rules, GameRules.Key<GameRules.BooleanValue> key, ServerLevel level) {
    return rules.m_46207_(key) && !OathfallDays.guided(level);
  }
}

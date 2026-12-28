package oathfall.fruits.mixin;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import spmovesets.spmovesets.movesets.CasterUtils;

/** Some moves (part of Pyro) hit with damage that belongs to nobody. Name the player, so it counts and grows with gear. */
@Mixin(value = CasterUtils.class, remap = false)
public class OwnedDamageMixin {
  @Inject(method = "genericOrMob", at = @At("HEAD"), cancellable = true)
  private static void oathfall$owned(ServerLevel level, LivingEntity caster, CallbackInfoReturnable<DamageSource> cir) {
    if (caster instanceof Player) cir.setReturnValue(new DamageSource(level.damageSources().generic().typeHolder(), caster, caster));
  }
}

package oathfall.fruits.mixin;

import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.entity.LivingEntity;
import oathfall.fruits.MoveSource;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/** While a move's effect ticks, MoveSource says which move it is. */
@Mixin(value = MobEffectInstance.class, remap = false)
public class EffectSourceMixin {
  @Redirect(method = "m_19550_", at = @At(value = "INVOKE", target = "Lnet/minecraft/world/effect/MobEffect;m_6742_(Lnet/minecraft/world/entity/LivingEntity;I)V"))
  private void oathfall$source(MobEffect effect, LivingEntity entity, int amplifier) {
    MoveSource source = MoveSource.ofEffect(effect, entity, amplifier);
    if (source == null) {
      effect.applyEffectTick(entity, amplifier);
      return;
    }
    MoveSource before = MoveSource.current();
    MoveSource.set(source);
    try {
      effect.applyEffectTick(entity, amplifier);
    } finally {
      MoveSource.set(before);
    }
  }
}

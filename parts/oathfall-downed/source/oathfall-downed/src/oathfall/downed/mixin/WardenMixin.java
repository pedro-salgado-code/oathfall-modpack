package oathfall.downed.mixin;

import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.monster.warden.Warden;
import oathfall.downed.OathfallDowned;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** The Warden follows its anger, and asks only this before it turns on someone (canTargetEntity). */
@Mixin(value = Warden.class, remap = false)
public class WardenMixin {
  @Inject(method = "m_219385_", at = @At("HEAD"), cancellable = true)
  private void oathfall$leaveDowned(Entity target, CallbackInfoReturnable<Boolean> result) {
    if (OathfallDowned.isDown(target)) result.setReturnValue(false);
  }
}

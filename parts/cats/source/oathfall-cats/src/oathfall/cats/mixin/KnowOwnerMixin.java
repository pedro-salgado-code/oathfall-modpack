package oathfall.cats.mixin;

import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.TamableAnimal;
import net.minecraft.world.entity.ai.goal.FollowOwnerGoal;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Cozy's Improved Cats 2.3 brings back a cat that was left behind with a follow goal that never looked up its owner.
 * The game then reads the owner's position from nothing and the whole server stops. Look the owner up first.
 */
@Mixin(value = FollowOwnerGoal.class, remap = false)
public class KnowOwnerMixin {
  @Shadow @Final private TamableAnimal f_25283_;
  @Shadow private LivingEntity f_25284_;

  @Inject(method = "m_25303_(III)Z", at = @At("HEAD"), cancellable = true)
  private void oathfall$knowOwner(int x, int y, int z, CallbackInfoReturnable<Boolean> result) {
    if (f_25284_ == null) f_25284_ = f_25283_.m_269323_();
    if (f_25284_ == null) result.setReturnValue(false);
  }
}

package oathfall.fruits.mixin;

import net.minecraft.client.KeyMapping;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Forge calls two keys the same even when they never work at the same time, and the Controls screen paints them red. */
@Mixin(KeyMapping.class)
public class SameKeyMixin {
  @Inject(method = "m_90850_", at = @At("HEAD"), cancellable = true, remap = false)
  private void onlyTogether(KeyMapping other, CallbackInfoReturnable<Boolean> same) {
    KeyMapping self = (KeyMapping) (Object) this;
    if (!self.getKeyConflictContext().conflicts(other.getKeyConflictContext()) && !other.getKeyConflictContext().conflicts(self.getKeyConflictContext())) {
      same.setReturnValue(false);
    }
  }
}

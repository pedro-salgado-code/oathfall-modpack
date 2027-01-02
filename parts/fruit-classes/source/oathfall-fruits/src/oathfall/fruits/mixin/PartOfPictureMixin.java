package oathfall.fruits.mixin;

import dev.ftb.mods.ftblibrary.icon.ImageIcon;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * The quest book can show a part of a picture (u0, v0, u1, v1), but the server sends a picture to the players as this text,
 * which leaves the part out. The shop shows a second copy of one of its niches that way. Only the server needs this.
 */
@Mixin(value = ImageIcon.class, remap = false)
public class PartOfPictureMixin {
  @Shadow public float minU;
  @Shadow public float minV;
  @Shadow public float maxU;
  @Shadow public float maxV;

  @Inject(method = "toString", at = @At("RETURN"), cancellable = true)
  private void withPart(CallbackInfoReturnable<String> text) {
    if (minU == 0 && minV == 0 && maxU == 1 && maxV == 1) return;
    text.setReturnValue(text.getReturnValue() + "; u0=" + minU + "; v0=" + minV + "; u1=" + maxU + "; v1=" + maxV);
  }
}

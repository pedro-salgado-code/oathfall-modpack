package oathfall.fruits.mixin;

import java.util.List;
import oathfall.fruits.FruitBook;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import spmovesets.spmovesets.movesets.manual.ManualBook;

/** The mod's manual, rewritten to the pack's rules. */
@Mixin(value = ManualBook.class, remap = false)
public class BookMixin {
  @Inject(method = "chapters", at = @At("RETURN"), cancellable = true)
  private static void oathfall$ours(ManualBook.Keys keys, CallbackInfoReturnable<List<ManualBook.Chapter>> chapters) {
    chapters.setReturnValue(FruitBook.chapters(chapters.getReturnValue(), keys));
  }
}

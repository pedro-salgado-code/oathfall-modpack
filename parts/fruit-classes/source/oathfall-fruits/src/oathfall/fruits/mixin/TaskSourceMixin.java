package oathfall.fruits.mixin;

import oathfall.fruits.MoveSource;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyVariable;
import spmovesets.spmovesets.movesets.reactions.ReactionScheduler;

/** What a move does later still belongs to that move. */
@Mixin(value = ReactionScheduler.class, remap = false)
public class TaskSourceMixin {
  @ModifyVariable(method = "schedule", at = @At("HEAD"), argsOnly = true)
  private static Runnable oathfall$remember(Runnable task) {
    return MoveSource.remember(task);
  }
}

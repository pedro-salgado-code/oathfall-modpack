package oathfall.fruits.mixin;

import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.phys.Vec3;
import net.spell_engine.internals.SpellTriggers;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import spmovesets.spmovesets.movesets.dodge.Dodge;
import spmovesets.spmovesets.movesets.dodge.DodgeManager;

/** Relics that work when you roll also work when you dodge the fruits' way. */
@Mixin(value = DodgeManager.class, remap = false)
public class DodgeIsRollMixin {
  @Inject(method = "tryDodge", at = @At("RETURN"))
  private static void oathfall$roll(ServerPlayer player, Dodge.Way way, Vec3 from, Vec3 to, CallbackInfoReturnable<String> cir) {
    if (cir.getReturnValue() == null) SpellTriggers.onRoll(player);
  }
}

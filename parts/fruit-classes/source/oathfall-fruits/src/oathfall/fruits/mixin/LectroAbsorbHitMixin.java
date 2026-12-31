package oathfall.fruits.mixin;

import net.minecraftforge.event.entity.living.LivingAttackEvent;
import oathfall.fruits.MoveSource;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import spmovesets.spmovesets.movesets.Elementos.Lectro.Ab4.EffectAb4;

/** Absorption strikes back from an event, not from its effect, so that hit needs to be told which move it is. */
@Mixin(value = EffectAb4.LectroAbsorbEvents.class, remap = false)
public class LectroAbsorbHitMixin {
  @Unique
  private static MoveSource oathfall$before;

  @Inject(method = "onAttack", at = @At("HEAD"))
  private static void oathfall$start(LivingAttackEvent event, CallbackInfo ci) {
    oathfall$before = MoveSource.current();
    MoveSource.set(new MoveSource(event.getEntity().getUUID(), 4, MoveSource.START));
  }

  @Inject(method = "onAttack", at = @At("RETURN"))
  private static void oathfall$end(LivingAttackEvent event, CallbackInfo ci) {
    MoveSource.set(oathfall$before);
  }
}

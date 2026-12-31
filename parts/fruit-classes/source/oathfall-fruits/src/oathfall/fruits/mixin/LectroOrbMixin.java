package oathfall.fruits.mixin;

import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.LivingEntity;
import oathfall.fruits.FruitTree;
import oathfall.fruits.MoveSource;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Constant;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.ModifyConstant;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import spmovesets.spmovesets.movesets.Elementos.Lectro.Ab6.EffectAb6;

/** The Electric Orb shocks twice as often, and its explosion is told apart from its flight. */
@Mixin(value = EffectAb6.class, remap = false)
public class LectroOrbMixin {
  @ModifyConstant(method = "flight", constant = {@Constant(intValue = 4), @Constant(intValue = 12)})
  private int oathfall$oftener(int ticks, LivingEntity caster) {
    return caster instanceof ServerPlayer player && FruitTree.has(player, "lectro_arcs") ? ticks / 2 : ticks;
  }

  @Inject(method = "startImpact", at = @At("HEAD"))
  private void oathfall$explodes(CallbackInfo ci) {
    MoveSource.finish();
  }

  @Inject(method = "impact", at = @At("HEAD"))
  private void oathfall$explosion(CallbackInfoReturnable<Boolean> over) {
    MoveSource.finish();
  }
}

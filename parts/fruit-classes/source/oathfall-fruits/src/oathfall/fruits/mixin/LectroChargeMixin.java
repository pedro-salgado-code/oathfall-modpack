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
import spmovesets.spmovesets.movesets.Elementos.Lectro.Ab3.EffectAb3;

/** The crash of Ultra-charge is wider, and its damage is told apart from the rush. */
@Mixin(value = EffectAb3.class, remap = false)
public class LectroChargeMixin {
  @ModifyConstant(method = "meteor", constant = @Constant(floatValue = 4.5F))
  private static float oathfall$wider(float radius, LivingEntity caster) {
    return caster instanceof ServerPlayer player && FruitTree.has(player, "lectro_meteor") ? 6.5F : radius;
  }

  @Inject(method = "meteor", at = @At("HEAD"))
  private static void oathfall$crash(CallbackInfo ci) {
    MoveSource.finish();
  }
}

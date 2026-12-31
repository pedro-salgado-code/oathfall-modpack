package oathfall.fruits.mixin;

import net.minecraft.server.level.ServerPlayer;
import oathfall.fruits.FruitTree;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.Constant;
import org.spongepowered.asm.mixin.injection.ModifyConstant;
import spmovesets.spmovesets.movesets.Elementos.Lectro.Ab4.EffectAb4;

/** Absorption heals twice as much, or gives its last slash twice as much for each hit it took. */
@Mixin(value = EffectAb4.class, remap = false)
public class LectroAbsorbMixin {
  @ModifyConstant(method = {"tickSlashes", "tickShocks"}, constant = @Constant(floatValue = 0.15F))
  private float oathfall$heal(float share, ServerPlayer player) {
    return FruitTree.has(player, "lectro_blood") ? share * 2 : share;
  }

  @ModifyConstant(method = "finale", constant = @Constant(floatValue = 0.4F))
  private float oathfall$absorbed(float share, ServerPlayer player) {
    return FruitTree.has(player, "lectro_shell") ? share * 2 : share;
  }
}

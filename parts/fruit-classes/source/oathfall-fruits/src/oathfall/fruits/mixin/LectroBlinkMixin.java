package oathfall.fruits.mixin;

import net.minecraft.server.level.ServerPlayer;
import oathfall.fruits.FruitTree;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.Constant;
import org.spongepowered.asm.mixin.injection.ModifyConstant;
import spmovesets.spmovesets.movesets.Elementos.Lectro.Ab5_God.EffectSparkMode;

/** God of Lightning chains 5 blinks instead of 3. */
@Mixin(value = EffectSparkMode.class, remap = false)
public class LectroBlinkMixin {
  @ModifyConstant(method = "dash", constant = @Constant(intValue = 2, ordinal = 1))
  private int oathfall$chain(int again, ServerPlayer player) {
    return FruitTree.has(player, "lectro_blinks") ? 4 : again;
  }
}

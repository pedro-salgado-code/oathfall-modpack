package oathfall.fruits.mixin;

import net.minecraft.server.level.ServerPlayer;
import oathfall.fruits.FruitTree;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.Constant;
import org.spongepowered.asm.mixin.injection.ModifyConstant;
import spmovesets.spmovesets.movesets.Elementos.Lectro.Ab5_God.Lectro_SparkMode;

/** God of Lightning lasts 30 seconds instead of 20. */
@Mixin(value = Lectro_SparkMode.class, remap = false)
public class LectroGodMixin {
  @ModifyConstant(method = "executeSparkMode", constant = @Constant(intValue = 400))
  private static int oathfall$longer(int ticks, ServerPlayer player) {
    return FruitTree.has(player, "lectro_eternal") ? 600 : ticks;
  }

  @ModifyConstant(method = "executeSparkMode", constant = @Constant(floatValue = 400))
  private static float oathfall$shown(float ticks, ServerPlayer player) {
    return FruitTree.has(player, "lectro_eternal") ? 600 : ticks;
  }
}

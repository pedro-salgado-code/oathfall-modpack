package oathfall.fruits.mixin;

import net.minecraft.server.level.ServerPlayer;
import oathfall.fruits.FruitTree;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.Constant;
import org.spongepowered.asm.mixin.injection.ModifyConstant;
import spmovesets.spmovesets.movesets.Elementos.Lectro.Ab2.Lectro_Ab2;

/** Spark has a fourth shot. */
@Mixin(value = Lectro_Ab2.class, remap = false)
public class LectroSparkMixin {
  @ModifyConstant(method = "executeElectricCannon", constant = @Constant(intValue = 3))
  private static int oathfall$fourth(int shots, ServerPlayer player) {
    return FruitTree.has(player, "lectro_fourth") ? 4 : shots;
  }
}

package oathfall.fruits.mixin;

import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.LivingEntity;
import oathfall.fruits.FruitTree;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.Constant;
import org.spongepowered.asm.mixin.injection.ModifyConstant;
import spmovesets.spmovesets.movesets.Elementos.Lectro.Ab1.Lectro_Ab1;

/** Thunder Clap jumps from enemy to enemy every second time instead of every fourth. The count beside the move follows. */
@Mixin(value = Lectro_Ab1.class, remap = false)
public class LectroClapMixin {
  @ModifyConstant(method = "cast", constant = @Constant(intValue = 4))
  private static int oathfall$sooner(int uses, LivingEntity caster) {
    return caster instanceof ServerPlayer player && FruitTree.has(player, "lectro_chain") ? 2 : uses;
  }

  @ModifyConstant(method = "syncCharges", constant = @Constant(intValue = 4))
  private static int oathfall$shown(int uses, ServerPlayer player) {
    return FruitTree.has(player, "lectro_chain") ? 2 : uses;
  }
}

package oathfall.fruits.mixin;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;
import oathfall.fruits.Altar;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/** What the altar gives is up to our rules. m_6227_ is use. */
@Mixin(targets = "spmovesets.spmovesets.Gacha.GachaBlock", remap = false)
public class AltarDrawMixin {
  @Redirect(method = "m_6227_", at = @At(value = "INVOKE", target = "Lspmovesets/spmovesets/Gacha/GachaRoll;roll(Lnet/minecraft/world/level/Level;)I"))
  private int draw(Level rolled, BlockState state, Level level, BlockPos pos, Player player, InteractionHand hand, BlockHitResult hit) {
    return Altar.draw((ServerPlayer) player);
  }
}

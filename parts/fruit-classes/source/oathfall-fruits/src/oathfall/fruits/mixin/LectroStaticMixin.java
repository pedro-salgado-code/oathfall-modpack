package oathfall.fruits.mixin;

import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.LivingEntity;
import oathfall.fruits.FruitTree;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import spmovesets.spmovesets.movesets.Pasivas.LectroPassive;

/** Tells the tree when a move used up the static charge. */
@Mixin(value = LectroPassive.class, remap = false)
public class LectroStaticMixin {
  @Inject(method = "spawnConsumeParticles", at = @At("HEAD"))
  private static void oathfall$spent(ServerPlayer player, LivingEntity target, int charge, CallbackInfo ci) {
    FruitTree.staticSpent(player, charge);
  }
}

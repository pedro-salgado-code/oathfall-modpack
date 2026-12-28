package oathfall.fruits.mixin;

import java.util.UUID;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import oathfall.fruits.OathfallFruits;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Moves skip whoever they should ignore, knockback and fire included. Without friendly fire that is every other player. */
@Mixin(targets = "spmovesets.spmovesets.party.PartyUtils", remap = false)
public class SparePlayersMixin {
  @Inject(method = "shouldIgnoreDamage(Ljava/util/UUID;Lnet/minecraft/world/entity/LivingEntity;)Z", at = @At("HEAD"), cancellable = true)
  private static void ignorePlayers(UUID attacker, LivingEntity target, CallbackInfoReturnable<Boolean> answer) {
    if (!OathfallFruits.settings().friendlyFire && target instanceof Player && !target.getUUID().equals(attacker)) answer.setReturnValue(true);
  }
}

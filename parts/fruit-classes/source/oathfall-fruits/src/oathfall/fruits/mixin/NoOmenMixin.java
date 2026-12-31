package oathfall.fruits.mixin;

import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.entity.player.Player;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/** Killing a Preacher or a Believer of Cult of Azazel gave Bad Omen, so the next village the player entered was raided. */
@Mixin(targets = {"com.benji.netherman.entity.BelieverVillagerEntity", "com.benji.netherman.entity.BelieverEntity"}, remap = false)
public class NoOmenMixin {
  @Redirect(method = "m_6667_", at = @At(value = "INVOKE", target = "Lnet/minecraft/world/entity/player/Player;m_7292_(Lnet/minecraft/world/effect/MobEffectInstance;)Z"))
  private boolean oathfall$noOmen(Player killer, MobEffectInstance omen) {
    return false;
  }
}

package oathfall.trails.mixin;

import net.minecraft.client.player.AbstractClientPlayer;
import oathfall.trails.Trails;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Better Combat adds this method to players, so this has to be applied after it. */
@Mixin(value = AbstractClientPlayer.class, priority = 2000)
public abstract class AttackStartMixin {
    @Inject(method = "playAttackAnimation", at = @At("HEAD"), remap = false)
    private void oathfall$attackStarts(String name, @Coerce Object hand, float length, float upswing, CallbackInfo ci) {
        Trails.attackStarts((AbstractClientPlayer) (Object) this, length);
    }
}

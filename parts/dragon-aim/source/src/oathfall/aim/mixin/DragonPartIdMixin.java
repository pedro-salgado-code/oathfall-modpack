package oathfall.aim.mixin;

import com.leon.saintsdragons.server.entity.part.DragonPartProvider;
import net.minecraft.world.entity.Entity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * The server numbers a Saint's Dragon's body parts right after the dragon itself, but the player's computer gave
 * them numbers of its own. A sword hit sent with such a number (Better Combat does this) reached nothing. When the
 * computer learns the dragon's number from the server, the parts get the server's numbers too.
 */
@Mixin(value = Entity.class, remap = false)
public class DragonPartIdMixin {
    @Inject(method = "m_20234_(I)V", at = @At("TAIL")) // Entity.setId
    private void oathfall$partIds(int id, CallbackInfo ci) {
        Entity self = (Entity) (Object) this;
        if (!(self instanceof DragonPartProvider dragon) || !self.m_9236_().f_46443_) return; // m_9236_ level, f_46443_ isClientSide
        Entity[] parts = dragon.dragonParts();
        for (int i = 0; i < parts.length; i++) parts[i].m_20234_(id + 1 + i);
    }
}

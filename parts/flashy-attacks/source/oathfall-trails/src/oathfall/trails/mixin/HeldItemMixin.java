package oathfall.trails.mixin;

import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.*;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.*;
import oathfall.trails.Trails;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** renderItem: the last point where the hand, with every animation applied, is known. */
@Mixin(ItemInHandRenderer.class)
public abstract class HeldItemMixin {
    @Inject(method = "m_269530_", at = @At("HEAD"), remap = false)
    private void oathfall$blade(LivingEntity who, ItemStack stack, ItemDisplayContext where, boolean left, PoseStack pose, MultiBufferSource buffers, int light, CallbackInfo ci) {
        if (who instanceof AbstractClientPlayer p && (where == ItemDisplayContext.THIRD_PERSON_RIGHT_HAND || where == ItemDisplayContext.THIRD_PERSON_LEFT_HAND)) Trails.blade(p, stack, where, left, pose);
    }
}

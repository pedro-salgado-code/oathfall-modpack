package oathfall.mac.mixin;

import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.BufferUploader;
import oathfall.mac.BadShapes;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;

@Mixin(BufferUploader.class)
abstract class DrawMixin {
    /** BufferUploader.upload, which every drawn buffer goes through. */
    @Inject(method = "m_231213_", at = @At("HEAD"), remap = false)
    private static void oathfall$check(BufferBuilder.RenderedBuffer shape, org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable<?> done) { BadShapes.check(shape); }

    /** BufferUploader.drawWithShader: leaves out what painted the world white before. */
    @Inject(method = "m_231202_", at = @At("HEAD"), remap = false, cancellable = true)
    private static void oathfall$skip(BufferBuilder.RenderedBuffer shape, org.spongepowered.asm.mixin.injection.callback.CallbackInfo done) { if (BadShapes.skip(shape)) done.cancel(); }

    @Inject(method = "m_231202_", at = @At("RETURN"), remap = false)
    private static void oathfall$drawn(BufferBuilder.RenderedBuffer shape, org.spongepowered.asm.mixin.injection.callback.CallbackInfo done) { BadShapes.drawn(); }
}

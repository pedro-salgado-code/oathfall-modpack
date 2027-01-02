package oathfall.mac.mixin;

import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.VertexSorting;
import net.minecraft.client.renderer.RenderType;
import oathfall.mac.BadShapes;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(RenderType.class)
abstract class TypeMixin {
    /** RenderType.end: the name of what is being drawn, for the report. */
    @Inject(method = "m_276775_", at = @At("HEAD"), remap = false)
    private void oathfall$in(BufferBuilder b, VertexSorting s, CallbackInfo done) { BadShapes.current = (RenderType) (Object) this; }

    @Inject(method = "m_276775_", at = @At("RETURN"), remap = false)
    private void oathfall$out(BufferBuilder b, VertexSorting s, CallbackInfo done) { BadShapes.current = null; }
}

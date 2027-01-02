package oathfall.mac.mixin;

import oathfall.mac.BadShapes;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Coerce;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Oculus draws creatures and effects in one go, so the name of each part comes from here. Without it, leaving out one part would leave out all of them. */
@Pseudo
@Mixin(targets = "net.irisshaders.batchedentityrendering.impl.BufferSegmentRenderer", remap = false)
abstract class SegmentMixin {
    @Inject(method = "drawInner", at = @At("HEAD"), remap = false)
    private void oathfall$in(@Coerce Object segment, CallbackInfo done) { BadShapes.segment(segment); }

    @Inject(method = "drawInner", at = @At("RETURN"), remap = false)
    private void oathfall$out(@Coerce Object segment, CallbackInfo done) { BadShapes.current = null; }
}

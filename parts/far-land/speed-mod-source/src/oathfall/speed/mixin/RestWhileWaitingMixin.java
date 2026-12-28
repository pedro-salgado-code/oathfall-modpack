package oathfall.speed.mixin;

import com.seibel.distanthorizons.core.api.internal.chunkUpdating.ChunkPosQueue;
import com.seibel.distanthorizons.core.api.internal.chunkUpdating.ChunkUpdateQueueManager;
import java.util.concurrent.locks.LockSupport;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * Distant Horizons 3.5.0 asks its queue again without a pause while the next piece of land is not ready or its
 * builders are full, which costs a whole processor core. A pass that found nothing to do now rests for 2 ms.
 */
@Mixin(value = ChunkUpdateQueueManager.class, remap = false)
public class RestWhileWaitingMixin {
  @Shadow @Final public ChunkPosQueue preUpdateQueue;
  @Unique private volatile boolean oathfall$sentWork;

  @Inject(method = "tryDispatchReadyChunkUpdate", at = @At("HEAD"))
  private void oathfall$startPass(CallbackInfo info) {
    oathfall$sentWork = false;
  }

  @Inject(
      method = "tryDispatchReadyChunkUpdate",
      at = @At(value = "INVOKE", target = "Lcom/seibel/distanthorizons/core/api/internal/chunkUpdating/ChunkPosQueue;popClosest()Lcom/seibel/distanthorizons/core/api/internal/chunkUpdating/ChunkUpdateData;"))
  private void oathfall$foundWork(CallbackInfo info) {
    oathfall$sentWork = true;
  }

  @Inject(method = "processQueue", at = @At("TAIL"))
  private void oathfall$rest(CallbackInfo info) {
    if (!oathfall$sentWork && preUpdateQueue.isEmpty()) LockSupport.parkNanos(2_000_000);
  }
}

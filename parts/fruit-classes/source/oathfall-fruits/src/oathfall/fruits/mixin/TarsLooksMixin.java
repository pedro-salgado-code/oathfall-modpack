package oathfall.fruits.mixin;

import net.minecraftforge.client.event.RenderLevelStageEvent;
import oathfall.fruits.FruitArmor;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Keeps the shards, planets and blades that float around the sets we use (Shadow Monarch has none). */
@Mixin(targets = {
    "de.tars.endgame.client.sets.ArzuZier", "de.tars.endgame.client.sets.AyazZier", "de.tars.endgame.client.sets.DaniloZier",
    "de.tars.endgame.client.sets.DemirZier", "de.tars.endgame.client.sets.DylanZier", "de.tars.endgame.client.sets.EvrenZier",
    "de.tars.endgame.client.sets.EzgiZier", "de.tars.endgame.client.sets.JanusZier", "de.tars.endgame.client.sets.KayraZier",
    "de.tars.endgame.client.sets.ShogunZier", "de.tars.endgame.client.sets.TolgaZier"}, remap = false)
public class TarsLooksMixin {
  @Inject(method = "beimWeltRender", at = @At("HEAD"))
  private static void oathfall$start(RenderLevelStageEvent event, CallbackInfo ci) {
    FruitArmor.drawing(true);
  }

  @Inject(method = "beimWeltRender", at = @At("RETURN"))
  private static void oathfall$end(RenderLevelStageEvent event, CallbackInfo ci) {
    FruitArmor.drawing(false);
  }
}

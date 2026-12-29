package oathfall.fruits.mixin;

import net.minecraft.world.entity.LivingEntity;
import oathfall.fruits.FruitArmor;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Every power of a Tars set asks first whether the whole set is worn. The answer is no, except for the ornaments that only look good. */
@Mixin(targets = {
    "de.tars.endgame.attacken.AbraxaSet", "de.tars.endgame.attacken.ArzuSet", "de.tars.endgame.attacken.AstravorSet",
    "de.tars.endgame.attacken.AyazSet", "de.tars.endgame.attacken.BeyzaSet", "de.tars.endgame.attacken.CansuSet",
    "de.tars.endgame.attacken.CigdemSet", "de.tars.endgame.attacken.DaniloSet", "de.tars.endgame.attacken.DemirSet",
    "de.tars.endgame.attacken.DylanSet", "de.tars.endgame.attacken.ErdkolossSet", "de.tars.endgame.attacken.EvrenSet",
    "de.tars.endgame.attacken.EzgiSet", "de.tars.endgame.attacken.GamzeSet", "de.tars.endgame.attacken.JanusSet",
    "de.tars.endgame.attacken.KaanSet", "de.tars.endgame.attacken.KayraSet", "de.tars.endgame.attacken.KettenkoenigSet",
    "de.tars.endgame.attacken.LiloSet", "de.tars.endgame.attacken.MammonSet", "de.tars.endgame.attacken.MordredSet",
    "de.tars.endgame.attacken.MrTntSet", "de.tars.endgame.attacken.ShogunSet", "de.tars.endgame.attacken.SymbiontSet",
    "de.tars.endgame.attacken.TarsSet", "de.tars.endgame.attacken.TitanwerkSet", "de.tars.endgame.attacken.TolgaSet",
    "de.tars.endgame.attacken.UrzeittyrannSet", "de.tars.endgame.attacken.VegetaSet", "de.tars.endgame.attacken.YildiraySet",
    "de.tars.endgame.attacken.ZehraSet", "de.tars.endgame.attacken.ZenitSet", "de.tars.endgame.event.IlyasSetBonusHandler"}, remap = false)
public class TarsPowersOffMixin {
  @Inject(method = "hatVollesSet", at = @At("HEAD"), cancellable = true)
  private static void oathfall$looksOnly(LivingEntity wearer, CallbackInfoReturnable<Boolean> worn) {
    if (!FruitArmor.onlyDrawing(wearer)) worn.setReturnValue(false);
  }
}

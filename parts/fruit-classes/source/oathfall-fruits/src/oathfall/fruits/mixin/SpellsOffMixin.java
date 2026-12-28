package oathfall.fruits.mixin;

import net.minecraft.world.entity.player.Player;
import net.spell_engine.internals.container.SpellContainerSource;
import oathfall.fruits.OathfallFruits;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** A player never has any Spell Engine spell: not from a weapon, a book or armor. The items stay as gear. */
@Mixin(value = SpellContainerSource.class, remap = false)
public class SpellsOffMixin {
  @Inject(method = "update", at = @At("HEAD"), cancellable = true)
  private static void oathfall$noSpells(Player player, CallbackInfo ci) {
    if (!OathfallFruits.settings().spellsOff) return;
    ((SpellContainerSource.Owner) player).setSpellContainers(SpellContainerSource.Result.EMPTY);
    ci.cancel();
  }
}

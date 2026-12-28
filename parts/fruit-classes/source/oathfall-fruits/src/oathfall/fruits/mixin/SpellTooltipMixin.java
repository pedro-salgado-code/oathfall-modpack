package oathfall.fruits.mixin;

import java.util.List;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.spell_engine.client.gui.SpellTooltip;
import oathfall.fruits.OathfallFruits;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Spells are off, so items no longer list any. */
@Mixin(value = SpellTooltip.class, remap = false)
public class SpellTooltipMixin {
  @Inject(method = "addSpellLines", at = @At("HEAD"), cancellable = true)
  private static void oathfall$none(ItemStack stack, TooltipFlag flag, List<Component> lines, CallbackInfo ci) {
    if (OathfallFruits.settings().spellsOff) ci.cancel();
  }
}

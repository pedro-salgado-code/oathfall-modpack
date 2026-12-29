package oathfall.fruits.mixin;

import net.minecraft.client.Minecraft;
import net.minecraft.world.item.ItemStack;
import net.spell_engine.api.spell.container.SpellChoice;
import net.spell_engine.api.spell.container.SpellContainer;
import net.spell_engine.api.spell.container.SpellContainerHelper;
import net.spell_engine.client.gui.SpellTooltip;
import oathfall.fruits.OathfallFruits;
import oathfall.fruits.Spells;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/** Items list the powers that still work and not the class spells. */
@Mixin(value = SpellTooltip.class, remap = false)
public class SpellTooltipMixin {
  @Redirect(method = "addSpellLines", at = @At(value = "INVOKE",
      target = "Lnet/spell_engine/api/spell/container/SpellContainerHelper;containerFromItemStack(Lnet/minecraft/world/item/ItemStack;)Lnet/spell_engine/api/spell/container/SpellContainer;"))
  private static SpellContainer oathfall$working(ItemStack stack) {
    SpellContainer container = SpellContainerHelper.containerFromItemStack(stack);
    return container == null || !OathfallFruits.settings().spellsOff ? container : Spells.working(container, Minecraft.getInstance().level);
  }

  @Redirect(method = "addSpellLines", at = @At(value = "INVOKE",
      target = "Lnet/spell_engine/spellbinding/spellchoice/SpellChoices;from(Lnet/minecraft/world/item/ItemStack;)Lnet/spell_engine/api/spell/container/SpellChoice;"))
  private static SpellChoice oathfall$noChoices(ItemStack stack) {
    return null;
  }
}

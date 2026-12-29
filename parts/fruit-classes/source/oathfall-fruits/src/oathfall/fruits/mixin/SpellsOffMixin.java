package oathfall.fruits.mixin;

import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.spell_engine.api.spell.container.SpellContainer;
import net.spell_engine.internals.container.SpellContainerSource;
import oathfall.fruits.OathfallFruits;
import oathfall.fruits.Spells;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/** Weapons and books give no spells to cast. Relics, legendary weapons and armor sets keep their powers. */
@Mixin(value = SpellContainerSource.class, remap = false)
public class SpellsOffMixin {
  @Redirect(method = "update", at = @At(value = "INVOKE",
      target = "Lnet/spell_engine/internals/container/SpellContainerSource$Owner;setSpellContainers(Lnet/spell_engine/internals/container/SpellContainerSource$Result;)V"))
  private static void oathfall$noClassSpells(SpellContainerSource.Owner owner, SpellContainerSource.Result all) {
    if (OathfallFruits.settings().spellsOff) {
      Level level = ((Player) owner).level();
      SpellContainer relics = Spells.usable(all.sources().stream().map(SpellContainerSource.SourcedContainer::container).toList(), level);
      boolean none = relics.spell_ids().isEmpty();
      all = new SpellContainerSource.Result(none ? SpellContainer.EMPTY : relics, Spells.of(relics, level), all.passives(), all.modifiers(), all.sources());
    }
    owner.setSpellContainers(all);
  }
}

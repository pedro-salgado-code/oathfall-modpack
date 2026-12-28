package oathfall.races.mixin;

import java.util.ArrayList;
import java.util.List;
import net.elementary.races.talents.TalentSpell;
import net.elementary.races.talents.TalentSpells;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Stomp numbers without a setting. Everything that uses or describes a power reads them from here. */
@Mixin(value = TalentSpells.class, remap = false)
public class SpellNumbersMixin {
  private static final int SLOWNESS_LEVEL = 3;
  private static final int DAMAGE = 4;

  @Inject(method = "resolve", at = @At("RETURN"), cancellable = true)
  private static void oathfall$stomp(String race, String id, CallbackInfoReturnable<TalentSpell> result) {
    TalentSpell spell = result.getReturnValue();
    switch (spell.id()) {
      case "stomp", "monolith_awake", "titan_march" -> result.setReturnValue(oathfall$with(spell, 2, 6));
      case "devastating_stomp" -> result.setReturnValue(oathfall$with(spell, 3, spell.value(DAMAGE)));
      default -> {}
    }
  }

  private static TalentSpell oathfall$with(TalentSpell spell, double slowness, double damage) {
    List<Double> values = new ArrayList<>(spell.values());
    values.set(SLOWNESS_LEVEL, slowness);
    values.set(DAMAGE, damage);
    return new TalentSpell(spell.id(), spell.icon(), spell.cooldown(), spell.activeSeconds(), values);
  }
}

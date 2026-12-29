package oathfall.fruits.mixin;

import java.util.List;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/** The Races mod writes each set's Spanish name under the item name, with no English text behind it. */
@Pseudo
@Mixin(targets = "net.elementary.races.RaceArmorItem", remap = false)
public class RaceArmorTitleMixin {
  @Redirect(method = "m_7373_", at = @At(value = "INVOKE", target = "Ljava/util/List;add(Ljava/lang/Object;)Z", ordinal = 0), remap = false)
  private boolean noSpanishTitle(List<Object> lines, Object title) { return false; }
}

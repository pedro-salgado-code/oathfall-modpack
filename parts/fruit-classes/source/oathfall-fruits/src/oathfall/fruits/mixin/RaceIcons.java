package oathfall.fruits.mixin;

import net.minecraft.client.gui.GuiGraphics;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Invoker;

/** The pictures of the race talents. Many powers borrow the picture of another one, and only the mod knows which. */
@Mixin(targets = "net.elementary.races.client.TalentArt", remap = false)
public interface RaceIcons {
  @Invoker("icon") static void draw(GuiGraphics g, String power, int x, int y, int size) { throw new AssertionError(); }
}

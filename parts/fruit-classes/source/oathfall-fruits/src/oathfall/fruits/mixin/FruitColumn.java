package oathfall.fruits.mixin;

import net.minecraft.client.gui.GuiGraphics;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;
import org.spongepowered.asm.mixin.gen.Invoker;
import spmovesets.spmovesets.movesets.HUD.AbilityHUD;

/** The brushes that SPMovesets paints its move column with, so that the race column (RaceColumn) looks the same. */
@Mixin(value = AbilityHUD.class, remap = false)
public interface FruitColumn {
  /** 0 while the move column is closed, 1 once it is open. */
  @Accessor("animProgress") static float open() { throw new AssertionError(); }
  @Invoker("renderMedievalFrame") void frame(GuiGraphics g, int x, int y, int w, int h, int color, int alpha, float time);
  @Invoker("renderSlotCaps") static void corners(GuiGraphics g, int x, int y, int size, int color) { throw new AssertionError(); }
  @Invoker("fillClockShade") static void clock(GuiGraphics g, int x, int y, int size, float left, int color) { throw new AssertionError(); }
  @Invoker("perimeterPoint") static int[] edge(int step, int x, int y, int w, int h) { throw new AssertionError(); }
  @Invoker("blendColor") static int blend(int from, int to, float part) { throw new AssertionError(); }
}

package oathfall;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.resources.ResourceLocation;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.RegisterGuiOverlaysEvent;
import net.minecraftforge.client.gui.overlay.ForgeGui;
import net.minecraftforge.client.gui.overlay.VanillaGuiOverlay;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.loading.FMLEnvironment;

/** Draws the background behind hearts, food, experience and hotbar. It grows when extra rows appear. */
@Mod("oathfall_hud")
public class Hud {
  /** Dark panel; the gold edge lies on top and fades separately. */
  private static final ResourceLocation BACK = new ResourceLocation("oathfall_hud", "textures/back.png");
  private static final ResourceLocation FRONT = new ResourceLocation("oathfall_hud", "textures/front.png");
  // Same numbers as in source/panel.py.
  private static final int WIDTH = 204;
  private static final int HEIGHT = 152;
  private static final int PANEL_TOP = 4;
  /** The upper line of the frame lies this far below the top of the highest row. */
  private static final int RAISE = 5;
  /** Heights as the game counts them, from the bottom of the screen: hotbar only, and with hearts and armor. */
  private static final int HOTBAR_ONLY = 39;
  private static final int WITH_ARMOR = 59;

  /** Item names and messages move up by this much, clear of the frame. */
  private static final int NAME_GAP = 6;

  private static int rows = WITH_ARMOR;

  public Hud() {
    if (FMLEnvironment.dist == Dist.CLIENT) Settings.register();
  }

  @Mod.EventBusSubscriber(modid = "oathfall_hud", value = Dist.CLIENT, bus = Mod.EventBusSubscriber.Bus.MOD)
  public static class Overlays {
    @SubscribeEvent
    public static void register(RegisterGuiOverlaysEvent event) {
      event.registerBelow(VanillaGuiOverlay.HOTBAR.id(), "panel", Hud::draw);
      event.registerBelow(VanillaGuiOverlay.ITEM_NAME.id(), "rows", Hud::measure);
    }
  }

  private static boolean hidden() {
    Minecraft game = Minecraft.m_91087_();
    return game.f_91066_.f_92062_ || game.f_91074_ == null || game.f_91074_.m_5833_();
  }

  private static void draw(ForgeGui gui, GuiGraphics graphics, float tick, int width, int height) {
    if (hidden()) return;
    gui.setupOverlayRenderState(true, false);
    int panel = rows - RAISE;
    int left = width / 2 - WIDTH / 2;
    int shown = Math.min(HEIGHT, panel + PANEL_TOP);
    layer(graphics, BACK, Settings.BACKGROUND.get(), left, height - panel - PANEL_TOP, shown);
    layer(graphics, FRONT, Settings.FRAME.get(), left, height - panel - PANEL_TOP, shown);
    graphics.m_280246_(1, 1, 1, 1);
  }

  private static void layer(GuiGraphics graphics, ResourceLocation art, int percent, int left, int top, int shown) {
    if (percent == 0) return;
    graphics.m_280246_(1, 1, 1, percent / 100f);
    graphics.m_280411_(art, left, top, WIDTH, shown, 0, 0, WIDTH, shown, WIDTH, HEIGHT);
  }

  /** The rows are only known after they are drawn, so the panel uses the numbers of the frame before. */
  private static void measure(ForgeGui gui, GuiGraphics graphics, float tick, int width, int height) {
    if (hidden()) return;
    boolean survival = gui.shouldDrawSurvivalElements();
    rows = Math.max(survival ? WITH_ARMOR : HOTBAR_ONLY, Math.max(gui.leftHeight, gui.rightHeight));
    gui.leftHeight = gui.rightHeight = Math.max(WITH_ARMOR, rows) + NAME_GAP;
  }
}

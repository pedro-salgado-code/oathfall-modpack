package oathfall;

import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.minecraftforge.client.ConfigScreenHandler;
import net.minecraftforge.client.gui.widget.ForgeSlider;
import net.minecraftforge.common.ForgeConfigSpec;
import net.minecraftforge.fml.ModLoadingContext;
import net.minecraftforge.fml.config.ModConfig;

/** How solid the artwork is, in percent. Mods > Oathfall HUD > Config, or config/oathfall_hud-client.toml. */
public class Settings extends Screen {
  static final ForgeConfigSpec.IntValue BACKGROUND;
  static final ForgeConfigSpec.IntValue FRAME;
  private static final ForgeConfigSpec SPEC;

  static {
    ForgeConfigSpec.Builder builder = new ForgeConfigSpec.Builder();
    BACKGROUND = builder.comment("Dark panel: 0 is invisible, 100 is solid.")
        .defineInRange("background_opacity", 50, 0, 100);
    FRAME = builder.comment("Gold edge: 0 is invisible, 100 is solid.")
        .defineInRange("frame_opacity", 80, 0, 100);
    SPEC = builder.build();
  }

  static void register() {
    ModLoadingContext context = ModLoadingContext.get();
    context.registerConfig(ModConfig.Type.CLIENT, SPEC);
    context.registerExtensionPoint(ConfigScreenHandler.ConfigScreenFactory.class,
        () -> new ConfigScreenHandler.ConfigScreenFactory((game, previous) -> new Settings(previous)));
  }

  private final Screen previous;

  private Settings(Screen previous) {
    super(Component.m_237113_("Oathfall HUD"));
    this.previous = previous;
  }

  @Override
  protected void m_7856_() {
    int left = f_96543_ / 2 - 100;
    int middle = f_96544_ / 2;
    m_142416_(new Opacity(left, middle - 56, "Background: ", BACKGROUND));
    m_142416_(new Opacity(left, middle - 32, "Gold edge: ", FRAME));
    m_142416_(Button.m_253074_(Component.m_237113_("Done"), button -> m_7379_()).m_252987_(left, middle - 4, 200, 20).m_253136_());
  }

  /** In a world there is no backdrop, so the HUD below shows each change at once. */
  @Override
  public void m_88315_(GuiGraphics graphics, int mouseX, int mouseY, float tick) {
    if (f_96541_.f_91073_ == null) m_280273_(graphics);
    graphics.m_280653_(f_96547_, f_96539_, f_96543_ / 2, f_96544_ / 2 - 70, 0xE8C37A);
    super.m_88315_(graphics, mouseX, mouseY, tick);
  }

  @Override
  public void m_7379_() {
    SPEC.save();
    f_96541_.m_91152_(previous);
  }

  private static class Opacity extends ForgeSlider {
    private final ForgeConfigSpec.IntValue setting;

    Opacity(int x, int y, String name, ForgeConfigSpec.IntValue setting) {
      super(x, y, 200, 20, Component.m_237113_(name), Component.m_237113_("%"), 0, 100, setting.get(), 5, 0, true);
      this.setting = setting;
    }

    @Override
    protected void m_5697_() {
      setting.set(getValueInt());
    }
  }
}

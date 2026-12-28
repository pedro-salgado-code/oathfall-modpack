package oathfall.menus.mixin;

import java.lang.reflect.Modifier;
import java.util.HashMap;
import java.util.Map;
import java.util.Set;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyVariable;

/** Minecraft writes menu titles in dark grey, which cannot be read on Alacrity's dark menus. */
@Mixin(GuiGraphics.class)
public class TitleColorMixin {
  @Unique private static final int DARK_GREY = 0x404040, LIGHT = 0xD8D2C4;

  /** Mod menus that draw a picture Alacrity also makes dark. All other mod menus are still light and keep dark titles. */
  @Unique private static final Set<String> DARK_MOD_MENUS = Set.of(
      "CuriosScreen", "ModEnchantmentScreen", "InventoryConnectorFilterScreen", "ItemFilterScreen");

  @Unique private static final Map<Class<?>, Boolean> KNOWN = new HashMap<>();

  @ModifyVariable(method = {
      "m_280056_(Lnet/minecraft/client/gui/Font;Ljava/lang/String;IIIZ)I",
      "m_280649_(Lnet/minecraft/client/gui/Font;Lnet/minecraft/util/FormattedCharSequence;IIIZ)I"},
      at = @At("HEAD"), argsOnly = true, ordinal = 2, remap = false)
  private int oathfall$readableTitle(int color) {
    if ((color & 0xFFFFFF) != DARK_GREY) return color;
    Minecraft game = Minecraft.m_91087_();
    Screen screen = game.f_91080_;
    if (screen == null || !KNOWN.computeIfAbsent(screen.getClass(), TitleColorMixin::oathfall$isDark)) return color;
    boolean alacrity = game.m_91099_().m_10523_().stream().anyMatch(id -> id.contains("Alacrity"));
    return alacrity ? color & 0xFF000000 | LIGHT : color;
  }

  @Unique
  private static boolean oathfall$isDark(Class<?> menu) {
    if (DARK_MOD_MENUS.contains(menu.getSimpleName())) return true;
    for (Class<?> c = menu; c != null; c = c.getSuperclass())
      if (c.getName().startsWith("net.minecraft.client.gui.screens.")) return !Modifier.isAbstract(c.getModifiers()) && c != Screen.class;
    return false;
  }
}

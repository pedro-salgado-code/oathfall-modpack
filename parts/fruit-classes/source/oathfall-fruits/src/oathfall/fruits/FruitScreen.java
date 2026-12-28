package oathfall.fruits;

import com.mojang.blaze3d.platform.InputConstants;
import java.util.List;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.ClientPlayerNetworkEvent;
import net.minecraftforge.client.event.RegisterKeyMappingsEvent;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/** The thirteen fruits to pick from: icons on the left, the moves of the one you look at on the right. */
public class FruitScreen extends Screen {
  private static final int WIDE = 404, HIGH = 206, CARD_W = 92, CARD_H = 21, GOLD = 0xFFFFC24A, GREY = 0xFFB9B9B9;
  static final KeyMapping KEY = new KeyMapping("key.oathfall_fruits.choose", InputConstants.KEY_F6, "key.categories.oathfall_fruits");

  private static List<FruitMenu.Fruit> waiting;  // offered, and neither taken nor dismissed yet
  private static int quiet;

  private final List<FruitMenu.Fruit> fruits;
  private int picked;
  private boolean sure;
  private Button choose;

  private FruitScreen(List<FruitMenu.Fruit> fruits) {
    super(Component.literal("Choose your fruit"));
    this.fruits = fruits;
  }

  static void offer(List<FruitMenu.Fruit> fruits) {
    waiting = fruits;
    quiet = 0;
  }

  private int left() { return (width - WIDE) / 2; }
  private int top() { return (height - HIGH) / 2; }

  @Override
  protected void init() {
    choose = addRenderableWidget(Button.builder(label(), button -> take()).bounds(left() + 200, top() + HIGH - 24, 196, 20).build());
  }

  private Component label() {
    return Component.literal(sure ? "Click again: this is for keeps" : "Choose this fruit");
  }

  private void take() {
    if (!sure) {
      sure = true;
      choose.setMessage(label());
      return;
    }
    waiting = null;
    minecraft.player.connection.sendCommand("fruit choose " + fruits.get(picked).id());
    minecraft.setScreen(null);
  }

  /** Esc: not now. The key brings it back, and so does joining again. */
  @Override
  public void onClose() {
    waiting = null;
    minecraft.player.displayClientMessage(Component.literal("Press ").append(KEY.getTranslatedKeyMessage())
        .append(" to choose your fruit."), false);
    super.onClose();
  }

  @Override
  public boolean isPauseScreen() { return false; }

  private int cardX(int i) { return left() + 8 + (i % 2) * (CARD_W + 2); }
  private int cardY(int i) { return top() + 24 + (i / 2) * (CARD_H + 3); }

  @Override
  public boolean mouseClicked(double x, double y, int button) {
    for (int i = 0; i < fruits.size(); i++) {
      if (x >= cardX(i) && x < cardX(i) + CARD_W && y >= cardY(i) && y < cardY(i) + CARD_H) {
        picked = i;
        sure = false;
        choose.setMessage(label());
        return true;
      }
    }
    return super.mouseClicked(x, y, button);
  }

  @Override
  public void render(GuiGraphics g, int mouseX, int mouseY, float partial) {
    renderBackground(g);
    int x = left(), y = top();
    g.fill(x, y, x + WIDE, y + HIGH, 0xF0101014);
    g.renderOutline(x, y, WIDE, HIGH, GOLD);
    g.drawString(font, "Choose your fruit. It is your class.", x + 8, y + 8, GOLD);
    for (int i = 0; i < fruits.size(); i++) {
      int cx = cardX(i), cy = cardY(i);
      boolean over = mouseX >= cx && mouseX < cx + CARD_W && mouseY >= cy && mouseY < cy + CARD_H;
      g.fill(cx, cy, cx + CARD_W, cy + CARD_H, i == picked ? 0xFF4A3A12 : over ? 0xFF33333B : 0xFF202026);
      if (i == picked) g.renderOutline(cx, cy, CARD_W, CARD_H, GOLD);
      g.renderItem(fruits.get(i).icon(), cx + 3, cy + 3);
      String name = fruits.get(i).id();
      g.drawString(font, Character.toUpperCase(name.charAt(0)) + name.substring(1), cx + 24, cy + 7, 0xFFFFFFFF);
    }
    FruitMenu.Fruit fruit = fruits.get(picked);
    int px = x + 204;
    g.renderItem(fruit.icon(), px, y + 22);
    g.drawString(font, fruit.name(), px + 22, y + 22, 0xFFFFFFFF);
    g.drawString(font, fruit.kind(), px + 22, y + 33, GOLD);
    g.drawString(font, "You start with the first two moves:", px, y + 52, GREY);
    FruitMenu.Move shown = null;
    int line = y + 66;
    for (int i = 0; i < fruit.moves().size(); i++) {
      if (i == 2) {
        g.drawString(font, "Earned by beating bosses:", px, line + 2, GREY);
        line += 16;
      }
      FruitMenu.Move move = fruit.moves().get(i);
      g.drawString(font, Component.literal((i + 1) + "  ").append(move.name()), px, line, i < 2 ? 0xFFFFFFFF : 0xFFDADADA);
      if (mouseX >= px && mouseX < x + WIDE - 6 && mouseY >= line - 1 && mouseY < line + 10) shown = move;
      line += 12;
    }
    super.render(g, mouseX, mouseY, partial);
    if (shown != null) g.renderTooltip(font, font.split(shown.text(), 180), mouseX, mouseY);
  }

  /** Opens the offered menu once nothing else is on screen, so it waits behind the race screen. */
  @Mod.EventBusSubscriber(modid = "oathfall_fruits", value = Dist.CLIENT)
  static class Waits {
    @SubscribeEvent
    public static void tick(TickEvent.ClientTickEvent event) {
      if (event.phase != TickEvent.Phase.END) return;
      Minecraft game = Minecraft.getInstance();
      if (game.player == null) return;
      while (KEY.consumeClick()) FruitMenu.CHANNEL.sendToServer(new FruitMenu.Ask());
      if (waiting == null || game.screen != null || game.getOverlay() != null) quiet = 0;
      else if (++quiet > 60) game.setScreen(new FruitScreen(waiting));
    }

    @SubscribeEvent
    public static void left(ClientPlayerNetworkEvent.LoggingOut event) {
      waiting = null;
    }
  }

  @Mod.EventBusSubscriber(modid = "oathfall_fruits", value = Dist.CLIENT, bus = Mod.EventBusSubscriber.Bus.MOD)
  static class Keys {
    @SubscribeEvent
    public static void register(RegisterKeyMappingsEvent event) {
      event.register(KEY);
    }
  }
}

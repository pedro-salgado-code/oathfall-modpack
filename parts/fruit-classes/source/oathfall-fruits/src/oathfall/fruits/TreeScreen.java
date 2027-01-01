package oathfall.fruits;

import java.util.Optional;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.ScreenEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.puffish.skillsmod.api.Skill;
import net.puffish.skillsmod.client.SkillsClientMod;
import net.puffish.skillsmod.client.config.skill.ClientSkillConfig;
import net.puffish.skillsmod.client.data.ClientCategoryData;
import net.puffish.skillsmod.client.gui.SkillsScreen;
import spmovesets.spmovesets.movesets.progression.ClientAbilityProgressData;
import spmovesets.spmovesets.movesets.progression.FruitAbilityRegistry;
import spmovesets.spmovesets.movesets.reactions.client.ReactionsScreen;

/** The skill screen takes over what the mod's own ability screen had besides the tree: how far the next move is, and the way to the element reactions. */
@Mod.EventBusSubscriber(modid = "oathfall_fruits", value = Dist.CLIENT)
public class TreeScreen {
  private static final int MARGIN = 32, NEXT_Y = 12, BUTTON_Y = 26, BUTTON_HEIGHT = 13, GOLD = 0xFFE0C070, CORNER = 20, ABOVE_ICONS = 250;
  private static final Component REACTIONS = Component.translatable("spmovesets.gui.reactions.name");

  /** Opens the tree of the player's fruit. */
  public static void open() {
    String fruit = ClientAbilityProgressData.fruitKey;
    SkillsClientMod.getInstance().openScreen(ClientAbilityProgressData.hasFruit() ? Optional.of(new ResourceLocation("oathfall_fruits", fruit)) : Optional.empty());
  }

  /** The number of each move, as on its key, and a word above the one that the next bosses unlock. */
  public static void drawOrder(GuiGraphics gg, ClientCategoryData tree) {
    String prefix = tree.getConfig().id().getPath() + "_move_";
    var font = Minecraft.getInstance().font;
    gg.pose().pushPose();
    gg.pose().translate(tree.getX() + gg.guiWidth() / 2f, tree.getY() + gg.guiHeight() / 2f, ABOVE_ICONS);
    gg.pose().scale(tree.getScale(), tree.getScale(), 1);
    for (ClientSkillConfig skill : tree.getConfig().skills().values()) {
      if (!skill.id().startsWith(prefix)) continue;
      Skill.State state = tree.getSkillState(skill);
      String number = skill.id().substring(prefix.length());
      int left = skill.x() - CORNER, top = skill.y() - CORNER;
      gg.fill(left, top, left + 9, top + 11, 0xFF101014);
      gg.drawString(font, number, left + 2, top + 2, state == Skill.State.UNLOCKED ? 0xFFFFFFFF : state == Skill.State.AVAILABLE ? GOLD : 0xFF808080);
      if (state == Skill.State.AVAILABLE) gg.drawCenteredString(font, "NEXT", skill.x(), top - 10, GOLD);
    }
    gg.pose().popPose();
  }

  private static boolean isTree(Screen screen) {
    return screen instanceof SkillsScreen && ClientAbilityProgressData.hasFruit();
  }

  private static int buttonLeft(Screen screen) {
    return screen.width - MARGIN - Minecraft.getInstance().font.width(REACTIONS) - 8;
  }

  private static boolean onButton(Screen screen, double x, double y) {
    return x >= buttonLeft(screen) && x < screen.width - MARGIN && y >= BUTTON_Y && y < BUTTON_Y + BUTTON_HEIGHT;
  }

  @SubscribeEvent
  public static void onDraw(ScreenEvent.Render.Post event) {
    Screen screen = event.getScreen();
    if (!isTree(screen)) return;
    GuiGraphics gg = event.getGuiGraphics();
    var font = Minecraft.getInstance().font;
    Component next = next();
    gg.drawString(font, next, screen.width - MARGIN - font.width(next), NEXT_Y, GOLD);
    boolean over = onButton(screen, event.getMouseX(), event.getMouseY());
    gg.fill(buttonLeft(screen), BUTTON_Y, screen.width - MARGIN, BUTTON_Y + BUTTON_HEIGHT, over ? 0xFF6A5A30 : 0xFF2A2A30);
    gg.renderOutline(buttonLeft(screen), BUTTON_Y, screen.width - MARGIN - buttonLeft(screen), BUTTON_HEIGHT, GOLD);
    gg.drawString(font, REACTIONS, buttonLeft(screen) + 4, BUTTON_Y + 3, 0xFFFFFFFF);
  }

  private static Component next() {
    var move = FruitAbilityRegistry.ability(ClientAbilityProgressData.fruitKey, ClientAbilityProgressData.nextTier);
    if (move == null) return Component.literal("You have every move");
    return Component.literal("Next move: ").append(Component.translatable(move.name()))
        .append(", " + ClientAbilityProgressData.xp + " of " + ClientAbilityProgressData.xpRequired + " bosses");
  }

  @SubscribeEvent
  public static void onClick(ScreenEvent.MouseButtonPressed.Pre event) {
    if (!isTree(event.getScreen()) || !onButton(event.getScreen(), event.getMouseX(), event.getMouseY())) return;
    Minecraft.getInstance().setScreen(new ReactionsScreen());
    event.setCanceled(true);
  }
}

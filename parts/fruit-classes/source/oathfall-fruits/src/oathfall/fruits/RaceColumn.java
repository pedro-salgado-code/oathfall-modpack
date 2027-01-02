package oathfall.fruits;

import java.util.Locale;
import java.util.Map;
import net.elementary.races.AbilityNotice;
import net.elementary.races.client.ClientAbilityNoticeEvent;
import net.elementary.races.client.ClientRaces;
import net.elementary.races.client.ClientSubraces;
import net.elementary.races.client.ClientTalents;
import net.elementary.races.client.HudSettings;
import net.elementary.races.client.HudState;
import net.elementary.races.talents.TalentSpell;
import net.minecraft.ChatFormatting;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.ChatScreen;
import net.minecraft.client.resources.language.I18n;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.RenderGuiEvent;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import oathfall.fruits.mixin.FruitColumn;
import oathfall.fruits.mixin.RaceIcons;
import spmovesets.spmovesets.client.settings.ClientSettings;
import spmovesets.spmovesets.movesets.HUD.AbilityHUD;
import spmovesets.spmovesets.movesets.awakening.client.AwakeningCinematicCamera;
import spmovesets.spmovesets.movesets.energy.ClientEnergyData;

/**
 * The race powers in a column like the fruit's moves, beside it: picture, key and recharge. The first power is at the
 * bottom, and the second one (evolved races) joins above it once it is learned. Without a fruit, or with the fruit off,
 * the column moves to the edge of the screen. It follows the size and place set for the move column.
 */
@Mod.EventBusSubscriber(modid = "oathfall_fruits", value = Dist.CLIENT)
public class RaceColumn {
  /** Sizes of the move column (AbilityHUD). */
  private static final int SLOT = 29, STEP = 31, ICON = 25, RIGHT = 12, BOTTOM = 15, TITLE = 16, EDGE = 4;
  /** Room for the fruit's energy bar and the marks beside it (Lectro's charges, Nita's shield). */
  private static final int BESIDE = 77;
  /** How far the move column is open when this one has made room for it. */
  private static final float MOVED_ASIDE = 0.35f;
  private static final int DARK = 0xFF0D0B08, FRAME = 0xFF2E251C, LIGHT = 0xFF4A3F30, SHADOW = 0xFF15110C, IRON = 0xFF5A4E3C, GREY = 0xFF9A8F80;
  private static final int FLASH_TICKS = 12;
  /** A jump takes a giant off the ground for less than this, and should not make the power blink. */
  private static final int BLOCKED_TICKS = 15;
  private static final Map<String, Integer> COLORS = Map.of("human", 0xFFE8C15A, "elf", 0xFF7BD66B, "dwarf", 0xFFD98B4A, "orc", 0xFFD9483B,
      "giant", 0xFFA9A299, "tiefling", 0xFFFF6A2B, "fairy", 0xFFF29BE0, "triton", 0xFF35C4CF, "lupine", 0xFF9DB4D6, "faun", 0xFFB5C24A);
  private static final AbilityHUD BRUSH = new AbilityHUD();
  private static final Slot first = new Slot(), second = new Slot();
  private static int blockedFor;

  /** One power, counted in ticks. */
  private static class Slot {
    private int left, total, flash;

    /** @return true when the power was just used */
    boolean tick(int now) {
      boolean used = now > left + 1;
      if (used) total = now;
      if (left > 0 && now == 0) flash = FLASH_TICKS;
      else if (flash > 0) flash--;
      left = now;
      return used;
    }
  }

  @SubscribeEvent
  public static void onTick(TickEvent.ClientTickEvent event) {
    Minecraft game = Minecraft.getInstance();
    if (event.phase != TickEvent.Phase.END || game.player == null || game.isPaused()) return;
    first.tick(HudState.state().cooldown());
    boolean used = second.tick(ClientSubraces.unlocked() ? ClientSubraces.cooldownTicks() : 0);
    if (used && game.player.tickCount > 100) explainSecond(game);   // not the rest of a recharge at login
    blockedFor = HudState.presentation().view() == HudState.View.BLOCKED ? blockedFor + 1 : 0;
  }

  private static void explainSecond(Minecraft game) {
    String power = ClientSubraces.definition().ultimate().id();
    if (!MoveHints.firstUses(power)) return;
    // The talent screen's text starts with how it relates to the first power, which is no news while using it.
    String text = I18n.get("subraces.elementary_races." + power + ".ability").replaceFirst("^[^.]*keeps your primary ability\\. ", "");
    MoveHints.say(game, MoveHints.beginning(game, I18n.get("talents.elementary_races.talent." + power + ".name") + ": ", text), 0);
  }

  /** What the race mod says about the first power, in the line above the hotbar that the moves use too. */
  @SubscribeEvent
  public static void onNotice(ClientAbilityNoticeEvent event) {
    Minecraft game = Minecraft.getInstance();
    AbilityNotice notice = event.notice().notice();
    if (game.player == null || !HudSettings.current().notifications) return;
    String power = ClientTalents.abilityName().getString(), value = Integer.toString(event.notice().value());
    MutableComponent said = Component.literal(HudSettings.current().messages.get(notice.name())
        .replace("{ability}", power).replace("{seconds}", value).replace("{count}", value));
    if (notice.kind() == AbilityNotice.Kind.WARNING) said.withStyle(ChatFormatting.GOLD);
    boolean started = notice == AbilityNotice.ACTIVATED || notice == AbilityNotice.HOWL_RESULT || notice == AbilityNotice.FLIGHT_START;
    if (started && MoveHints.firstUses(ClientTalents.ability().id())) {
      MutableComponent how = MoveHints.beginning(game, power + ": ", ClientTalents.abilityDescription().getString());
      said = notice == AbilityNotice.ACTIVATED ? how : how.append("\n").append(said);
    }
    MoveHints.say(game, said, 0);
  }

  @SubscribeEvent
  public static void onDraw(RenderGuiEvent.Post event) {
    Minecraft game = Minecraft.getInstance();
    if (game.player == null || game.options.hideGui || game.player.isSpectator() || !game.player.isAlive() || !HudSettings.current().enabled
        || game.screen != null && !(game.screen instanceof ChatScreen) || ClientTalents.snapshot() == null
        || AwakeningCinematicCamera.active()) return;
    GuiGraphics g = event.getGuiGraphics();
    float scale = ClientSettings.hudScale(), time = System.currentTimeMillis() % 600000L / 1000f;
    boolean fruit = ClientEnergyData.fruitType != null && !ClientEnergyData.fruitType.equals("NONE");
    int beside = fruit ? (int) Math.round(BESIDE * Mth.smoothstep(Math.min(1, FruitColumn.open() / MOVED_ASIDE))) : 0;
    int x = Math.round(g.guiWidth() / scale) - RIGHT - SLOT - beside, bottom = Math.round(g.guiHeight() / scale) - BOTTOM;
    String race = HudState.state().race();
    int color = COLORS.getOrDefault(race, 0xFFD09C52);
    int slots = ClientSubraces.unlocked() ? 2 : 1, top = bottom - slots * STEP - TITLE;

    g.pose().pushPose();
    g.pose().translate(ClientSettings.get().hudOffsetX, ClientSettings.get().hudOffsetY, 0);
    g.pose().scale(scale, scale, 1);
    ((FruitColumn) BRUSH).frame(g, x - EDGE, top - EDGE, SLOT + 2 * EDGE, bottom - top + 2 * EDGE, color, 255, time);
    Component title = Component.literal(ClientRaces.catalog().get(race).name()).withStyle(ChatFormatting.BOLD);
    g.drawString(game.font, title, x + (SLOT - game.font.width(title)) / 2, top, color);
    g.fill(x, top + 13, x + SLOT, top + 14, FRAME);

    boolean enabled = ClientRaces.activeAbilitiesEnabled();
    boolean blocked = blockedFor > BLOCKED_TICKS;
    float active = HudState.presentation().view() == HudState.View.ACTIVE ? HudState.duration() : 0;
    slot(game, g, first, x, bottom - STEP, key("key.elementary_races.ability"), color, blocked, active, time, () -> firstIcon(g, race, x + 2, bottom - STEP + 2));
    if (slots == 2) {
      int y = bottom - 2 * STEP;
      slot(game, g, second, x, y, key("key.elementary_races.subrace"), color, !enabled || game.player.isPassenger(), 0, time,
          () -> RaceIcons.draw(g, ClientSubraces.definition().ultimate().id(), x + 2, y + 2, ICON));
    }
    g.pose().popPose();
  }

  /** The race's own picture for the power everybody starts with, and the talent's picture once a final talent replaced it. */
  private static void firstIcon(GuiGraphics g, String race, int x, int y) {
    TalentSpell power = ClientTalents.ability();
    if (power.id().equals(ClientTalents.snapshot().spells().get(0).id())) {
      g.blit(new ResourceLocation("elementary_races", "textures/gui/hud/abilities/" + race + ".png"), x, y, ICON, ICON, 0, 0, 72, 72, 72, 72);
    } else {
      RaceIcons.draw(g, power.icon(), x, y, ICON);
    }
  }

  private static String key(String action) {
    for (KeyMapping key : Minecraft.getInstance().options.keyMappings) {
      if (key.getName().equals(action)) return key.isUnbound() ? "" : key.getTranslatedKeyMessage().getString();
    }
    return "";
  }

  /** @param active how much of the effect is left, 0 when it is over */
  private static void slot(Minecraft game, GuiGraphics g, Slot slot, int x, int y, String key, int color, boolean blocked, float active, float time, Runnable icon) {
    boolean recharging = slot.left > 0 && active <= 0, ready = slot.left == 0 && active <= 0 && !blocked;
    int ix = x + 2, iy = y + 2, bright = FruitColumn.blend(color, -1, 0.35f);
    g.fill(x - 1, y, x + SLOT + 1, y + SLOT, DARK);
    g.fill(x, y - 1, x + SLOT, y + SLOT + 1, DARK);
    g.fill(x, y, x + SLOT, y + SLOT, SHADOW);
    g.fill(x, y, x + SLOT - 1, y + SLOT - 1, LIGHT);
    g.fill(x + 1, y + 1, x + SLOT - 1, y + SLOT - 1, FRAME);
    g.fill(ix, iy, ix + ICON, iy + ICON, DARK);

    float tint = blocked && !recharging ? 0.45f : recharging ? 0.78f : 1, flash = slot.flash / (float) FLASH_TICKS;
    g.setColor(tint, tint, tint, 1);
    g.pose().pushPose();
    g.pose().translate(ix + ICON / 2f, iy + ICON / 2f, 0);
    g.pose().scale(1 + 0.22f * flash, 1 + 0.22f * flash, 1);
    g.pose().translate(-ix - ICON / 2f, -iy - ICON / 2f, 0);
    icon.run();
    g.pose().popPose();
    g.setColor(1, 1, 1, 1);

    if (recharging) FruitColumn.clock(g, ix, iy, ICON, Math.min(1, slot.left / (float) Math.max(1, slot.total)), 0xB4000000);
    if (active > 0) {
      g.fill(ix, iy + ICON - 4, ix + ICON, iy + ICON, DARK);
      g.fill(ix + 1, iy + ICON - 3, ix + 1 + Math.round((ICON - 2) * active), iy + ICON - 1, bright);
    }
    float breath = 0.5f + 0.5f * Mth.sin(time * (active > 0 ? 6 : 2));
    FruitColumn.corners(g, x, y, SLOT, ready ? FruitColumn.blend(color, -1, 0.1f + 0.15f * breath) : active > 0 ? FruitColumn.blend(color, -1, 0.3f + 0.5f * breath) : IRON);
    if (ready) {   // the spark that runs around a move that can be used
      int around = 4 * (SLOT + 1), head = (int) (time * 0.28f % 1 * around);
      for (int i = 0; i < 6; i++) {
        int[] at = FruitColumn.edge(Math.floorMod(head - i, around), x - 1, y - 1, SLOT + 1, SLOT + 1);
        g.fill(at[0], at[1], at[0] + 1, at[1] + 1, (int) (255 * (1 - i / 6f) * 0.85f) << 24 | FruitColumn.blend(color, -1, 0.6f) & 0xFFFFFF);
      }
    }
    if (!key.isEmpty()) {
      String shown = game.font.width(key) > 13 ? key.substring(0, 1).toUpperCase() : key;
      int w = Math.max(9, game.font.width(shown) + 3);
      g.fill(x + 1, y + 1, x + 1 + w, y + 11, DARK);
      g.fill(x + 1, y + 1, x + w, y + 10, 0xFF241E15);
      g.fill(x + 1, y + 1, x + w, y + 2, LIGHT);
      g.fill(x + 2, y + 9, x + w - 1, y + 10, ready ? color : IRON);
      int ink = ready || active > 0 ? -1 : GREY;
      if (shown.equals(",") || shown.equals(".")) {   // the font's are one dot at the foot of the line, and look the same
        g.fill(x + 4, y + 4, x + 6, y + 6, ink);
        if (shown.equals(",")) {
          g.fill(x + 5, y + 6, x + 6, y + 7, ink);
          g.fill(x + 4, y + 7, x + 5, y + 8, ink);
        }
      } else {
        g.drawString(game.font, shown, x + 1 + (w - game.font.width(shown)) / 2, y + 2, ink, false);
      }
    }
    if (recharging) {
      String seconds = slot.left >= 60 ? String.valueOf((slot.left + 19) / 20) : String.format(Locale.ROOT, "%.1f", slot.left / 20f);
      g.drawCenteredString(game.font, seconds, ix + ICON / 2 + 1, iy + 11, slot.left < 20 ? bright : -1);
    }
    if (flash > 0) g.fill(ix, iy, ix + ICON, iy + ICON, (int) (flash * 140) << 24 | 0xFFFFFF);
  }
}

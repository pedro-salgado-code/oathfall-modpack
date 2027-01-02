package oathfall.mac;

import com.mojang.blaze3d.pipeline.RenderTarget;
import com.mojang.blaze3d.platform.GlStateManager;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.logging.LogUtils;
import java.lang.reflect.Field;
import java.nio.ByteBuffer;
import java.util.*;
import net.minecraft.client.Minecraft;
import net.minecraft.network.chat.Component;
import net.minecraftforge.client.event.RenderLevelStageEvent;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.eventbus.api.EventPriority;
import org.lwjgl.opengl.GL11;
import org.lwjgl.opengl.GL15;
import org.lwjgl.opengl.GL30;
import org.lwjgl.system.MemoryStack;
import org.slf4j.Logger;

/** Looks at the finished world once in a while. When it is white, the next picture is looked at after every drawing step, and the first white step is named. */
final class WhiteWorld {
    private static final Logger LOG = LogUtils.getLogger();
    /** Waiting for the graphics chip costs time, so the normal look is rare and the close look rarer still. */
    private static final long LOOK_EVERY = 1000, REPORT_EVERY = 15000;
    private static final String FRUIT_LIGHT = "spmovesets.spmovesets.client.fx.FxLights";

    private static final List<String> steps = new ArrayList<>();
    private static String firstWhite, lastStep, view;
    static boolean close, inWorld;
    static String culprit;
    private static boolean wasWhite;
    private static long nextLook, nextReport, nextView;

    static void start() {
        try {
            field(FRUIT_LIGHT, "enabled").setBoolean(null, false);
            LOG.info("[Oathfall Mac] The light of fruit moves is off");
        } catch (ReflectiveOperationException e) {
            LOG.warn("[Oathfall Mac] The light of fruit moves could not be turned off: {}", e.toString());
        }
        MinecraftForge.EVENT_BUS.addListener(EventPriority.HIGHEST, (RenderLevelStageEvent e) -> step(e, "before "));
        MinecraftForge.EVENT_BUS.addListener(EventPriority.LOWEST, (RenderLevelStageEvent e) -> step(e, "after "));
    }

    private static void step(RenderLevelStageEvent e, String when) {
        if (when.equals("before ") && e.getStage() == RenderLevelStageEvent.Stage.AFTER_SKY) { inWorld = true; wasWhite = true; }
        if (when.equals("after ") && e.getStage() == RenderLevelStageEvent.Stage.AFTER_LEVEL) inWorld = false;
        if (when.equals("before ") && e.getStage() == RenderLevelStageEvent.Stage.AFTER_SOLID_BLOCKS) view(e);
        boolean last = e.getStage() == RenderLevelStageEvent.Stage.AFTER_LEVEL && when.equals("after ");
        long now = System.currentTimeMillis();
        if (close) {
            String name = when + e.getStage();
            int[] seen = look();
            wasWhite = white(seen);
            if (wasWhite) {
                if (firstWhite == null) firstWhite = name + ", last good step: " + lastStep;
            } else firstWhite = null;
            lastStep = name;
            steps.add(name + " " + hex(seen));
            if (last) {
                if (firstWhite != null) report();
                close = false;
            }
        } else if (last && now >= nextLook) {
            nextLook = now + LOOK_EVERY;
            if (now >= nextReport && white(look())) {
                close = true;
                steps.clear();
                firstWhite = lastStep = view = culprit = null;
            }
        }
    }

    /** The camera, the lens and the fog of this picture. One broken number in them makes the whole world vanish or turn into one color. */
    private static void view(RenderLevelStageEvent e) {
        var camera = e.getCamera();
        float[] color = RenderSystem.getShaderFogColor(), behind = new float[4];
        GL11.glGetFloatv(GL11.GL_COLOR_CLEAR_VALUE, behind);
        float start = RenderSystem.getShaderFogStart(), end = RenderSystem.getShaderFogEnd(), sum = start + end + camera.getXRot() + camera.getYRot();
        for (float c : color) sum += c;
        boolean broken = !Float.isFinite(sum) || !e.getProjectionMatrix().isFinite() || !e.getPoseStack().last().pose().isFinite()
            || !Double.isFinite(camera.getPosition().x + camera.getPosition().y + camera.getPosition().z) || end < 4 || color[0] > 1.01F || color[1] > 1.01F || color[2] > 1.01F;
        if (!broken && !close) return;
        view = "camera " + camera.getPosition() + " pitch " + camera.getXRot() + " yaw " + camera.getYRot() + ", lens " + e.getProjectionMatrix().toString().replaceAll("\\s+", " ")
            + ", turn " + e.getPoseStack().last().pose().toString().replaceAll("\\s+", " ") + ", fog " + Arrays.toString(color) + " from " + start + " to " + end + ", behind everything " + Arrays.toString(behind);
        if (broken && System.currentTimeMillis() >= nextView) {
            nextView = System.currentTimeMillis() + REPORT_EVERY;
            LOG.warn("[Oathfall Mac] BROKEN VIEW: {}", view);
        }
    }

    /** True when the picture was not white at the last look and is now. */
    static boolean turnedWhite() {
        boolean now = white(look()), turned = now && !wasWhite;
        wasWhite = now;
        return turned;
    }

    private static void report() {
        nextReport = System.currentTimeMillis() + REPORT_EVERY;
        Minecraft mc = Minecraft.getInstance();
        LOG.warn("[Oathfall Mac] WHITE WORLD. First white: {}", firstWhite);
        LOG.warn("[Oathfall Mac] Steps: {}", String.join(" | ", steps));
        LOG.warn("[Oathfall Mac] View: {}. Shapes: {}. Far land on: {}. Fruit light on: {}. Lights: {}", view, BadShapes.summary(), farLand(), read(FRUIT_LIGHT, "enabled"), lights());
        LOG.warn("[Oathfall Mac] At {} in {}, effects {}, holding {}", mc.gameRenderer.getMainCamera().getPosition(),
            mc.level.getBiome(mc.player.blockPosition()).unwrapKey().map(k -> k.location().toString()).orElse("?"), mc.player.getActiveEffects(), mc.player.getMainHandItem());
        mc.player.sendSystemMessage(Component.literal("[Oathfall Mac] White world. " + (culprit != null ? "Painted by " + shortName(culprit) + ". It is left out for 10 minutes." : "First white: " + firstWhite)));
    }

    /** The name of a drawing type and its picture file, without the rest of its settings. */
    static String shortName(String type) {
        var name = java.util.regex.Pattern.compile("RenderType\\[([^:\\]]+)").matcher(type);
        var file = java.util.regex.Pattern.compile("[a-z0-9_.-]+:[a-z0-9_./-]+\\.png").matcher(type);
        return (name.find() ? name.group(1) : type) + (file.find() ? " " + file.group() : "");
    }

    /** Nine points of the picture, without the hands and the HUD, which come later. */
    private static int[] look() {
        RenderTarget main = Minecraft.getInstance().getMainRenderTarget();
        int before = GL11.glGetInteger(GL30.GL_READ_FRAMEBUFFER_BINDING), pack = GL11.glGetInteger(GL30.GL_PIXEL_PACK_BUFFER_BINDING);
        int[] out = new int[9];
        GlStateManager._glBindFramebuffer(GL30.GL_READ_FRAMEBUFFER, main.frameBufferId);
        if (pack != 0) GL15.glBindBuffer(GL30.GL_PIXEL_PACK_BUFFER, 0);
        try (MemoryStack stack = MemoryStack.stackPush()) {
            ByteBuffer pixel = stack.malloc(4);
            for (int i = 0; i < 9; i++) {
                GL11.glReadPixels(main.width * (1 + i % 3 * 2) / 6, main.height * (1 + i / 3 * 2) / 6, 1, 1, GL11.GL_RGBA, GL11.GL_UNSIGNED_BYTE, pixel);
                out[i] = (pixel.get(0) & 255) << 16 | (pixel.get(1) & 255) << 8 | pixel.get(2) & 255;
            }
        }
        if (pack != 0) GL15.glBindBuffer(GL30.GL_PIXEL_PACK_BUFFER, pack);
        GlStateManager._glBindFramebuffer(GL30.GL_READ_FRAMEBUFFER, before);
        return out;
    }

    private static boolean white(int[] seen) {
        for (int c : seen) if (c != 0xFFFFFF) return false;
        return true;
    }

    private static String hex(int[] seen) {
        StringJoiner s = new StringJoiner(" ");
        for (int c : seen) s.add(String.format("%06x", c));
        return s.toString();
    }

    private static Field field(String type, String name) throws ReflectiveOperationException {
        Field f = Class.forName(type).getDeclaredField(name);
        f.setAccessible(true);
        return f;
    }

    private static Object read(String type, String name) {
        try { return field(type, name).get(null); } catch (ReflectiveOperationException e) { return "?"; }
    }

    private static Object farLand() {
        try {
            Object entry = read("com.seibel.distanthorizons.core.config.Config$Client", "quickEnableRendering");
            return entry.getClass().getMethod("get").invoke(entry);
        } catch (ReflectiveOperationException e) { return "?"; }
    }

    private static String lights() {
        if (!(read(FRUIT_LIGHT, "ready") instanceof Map<?, ?> ready)) return "?";
        StringJoiner out = new StringJoiner("; ", ready.size() + " [", "]");
        try {
            for (Object light : ready.values()) {
                StringJoiner one = new StringJoiner(" ");
                for (Field f : light.getClass().getDeclaredFields()) { f.setAccessible(true); one.add(f.getName() + "=" + f.get(light)); }
                out.add(one.toString());
            }
        } catch (ReflectiveOperationException e) { return e.toString(); }
        return out.toString();
    }
}

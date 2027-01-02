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
    private static String firstWhite, lastStep, fog;
    private static boolean close;
    private static long nextLook, nextReport;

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
        boolean last = e.getStage() == RenderLevelStageEvent.Stage.AFTER_LEVEL && when.equals("after ");
        long now = System.currentTimeMillis();
        if (close) {
            String name = when + e.getStage();
            int[] seen = look();
            if (white(seen)) {
                if (firstWhite == null) firstWhite = name + ", last good step: " + lastStep;
            } else firstWhite = null;
            lastStep = name;
            steps.add(name + " " + hex(seen));
            if (fog == null && e.getStage() == RenderLevelStageEvent.Stage.AFTER_SOLID_BLOCKS)
                fog = Arrays.toString(RenderSystem.getShaderFogColor()) + " from " + RenderSystem.getShaderFogStart() + " to " + RenderSystem.getShaderFogEnd();
            if (last) {
                if (firstWhite != null) report();
                close = false;
            }
        } else if (last && now >= nextLook) {
            nextLook = now + LOOK_EVERY;
            if (now >= nextReport && white(look())) {
                close = true;
                steps.clear();
                firstWhite = lastStep = fog = null;
            }
        }
    }

    private static void report() {
        nextReport = System.currentTimeMillis() + REPORT_EVERY;
        Minecraft mc = Minecraft.getInstance();
        LOG.warn("[Oathfall Mac] WHITE WORLD. First white: {}", firstWhite);
        LOG.warn("[Oathfall Mac] Steps: {}", String.join(" | ", steps));
        LOG.warn("[Oathfall Mac] Fog: {}. Far land on: {}. Fruit light on: {}. Lights: {}", fog, farLand(), read(FRUIT_LIGHT, "enabled"), lights());
        LOG.warn("[Oathfall Mac] At {} in {}, effects {}, holding {}", mc.gameRenderer.getMainCamera().getPosition(),
            mc.level.getBiome(mc.player.blockPosition()).unwrapKey().map(k -> k.location().toString()).orElse("?"), mc.player.getActiveEffects(), mc.player.getMainHandItem());
        mc.player.sendSystemMessage(Component.literal("[Oathfall Mac] White world. First white: " + firstWhite));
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

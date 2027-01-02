package oathfall.mac;

import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.VertexFormat;
import com.mojang.logging.LogUtils;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.util.*;
import net.minecraft.client.renderer.RenderType;
import org.slf4j.Logger;

/** Finds shapes with a broken position ("not a number", endless or absurdly far) before they are drawn, and takes them out. */
public final class BadShapes {
    private static final Logger LOG = LogUtils.getLogger();
    private static final float FAR = Float.parseFloat(System.getProperty("oathfall.mac.far", "1000000"));
    private static final Map<String, Integer> seen = new LinkedHashMap<>();
    public static RenderType current;
    public static boolean on;
    static long draws;
    /** What painted the whole world white, and until when it is left out. */
    private static final Map<String, Long> blocked = new HashMap<>();
    private static final long LEAVE_OUT = 600_000;

    /** True when this shape must not be drawn. */
    public static boolean skip(BufferBuilder.RenderedBuffer shape) {
        if (!on || blocked.isEmpty() || !WhiteWorld.inWorld) return false;
        Long until = blocked.get(name());
        if (until == null) return false;
        if (System.currentTimeMillis() > until) { blocked.remove(name()); return false; }
        shape.release();
        return true;
    }

    /** After a shape was drawn, only in the one picture that is looked at closely. */
    public static void drawn() {
        if (!on || !WhiteWorld.close || !WhiteWorld.inWorld) return;
        if (!WhiteWorld.turnedWhite()) return;
        String name = name();
        if (!name.contains("batchedentityrendering")) blocked.put(name, System.currentTimeMillis() + LEAVE_OUT);
        WhiteWorld.culprit = name;
        LOG.warn("[Oathfall Mac] PAINTED WHITE BY {}. It is left out for 10 minutes. Shader {}, color {}, from {}", name,
            RenderSystem.getShader() == null ? "?" : RenderSystem.getShader().getName(), Arrays.toString(RenderSystem.getShaderColor()), callers(2));
    }

    private static java.lang.reflect.Method typeOf;

    /** The type of one part of an Oculus batch. */
    public static void segment(Object part) {
        if (!on) return;
        try {
            if (typeOf == null) { typeOf = part.getClass().getMethod("type"); typeOf.setAccessible(true); }
            current = (RenderType) typeOf.invoke(part);
        } catch (ReflectiveOperationException e) { current = null; }
    }

    private static String name() {
        if (current != null) return current.toString();
        return StackWalker.getInstance().walk(s -> s.map(f -> f.getClassName() + "." + f.getMethodName())
            .filter(n -> !n.startsWith("oathfall.mac") && !n.startsWith("com.mojang.blaze3d")).findFirst().orElse("?"));
    }

    private static String callers(int skip) {
        StringJoiner from = new StringJoiner(" < ");
        StackWalker.getInstance().walk(s -> s.skip(skip + 1).limit(14).toList()).forEach(f -> from.add(f.getClassName().replaceAll(".*\\.", "") + "." + f.getMethodName()));
        return from.toString();
    }

    public static void check(BufferBuilder.RenderedBuffer shape) {
        if (!on) return;
        draws++;
        BufferBuilder.DrawState state = shape.drawState();
        int size = state.format().getVertexSize(), count = state.vertexCount();
        if (count == 0 || state.format().getElements().get(0) != DefaultVertexFormat.ELEMENT_POSITION) return;
        ByteBuffer data = shape.vertexBuffer().order(ByteOrder.nativeOrder());
        int base = data.position();
        if (data.remaining() < count * size) return;
        int group = state.mode() == VertexFormat.Mode.QUADS || state.mode() == VertexFormat.Mode.LINES ? 4 : state.mode() == VertexFormat.Mode.TRIANGLES ? 3 : count;
        int broken = 0;
        float[] first = null;
        for (int from = 0; from < count; from += group) {
            int to = Math.min(count, from + group);
            boolean bad = false;
            for (int v = from; v < to && !bad; v++) {
                int at = base + v * size;
                float x = data.getFloat(at), y = data.getFloat(at + 4), z = data.getFloat(at + 8);
                if (!(Math.abs(x) < FAR && Math.abs(y) < FAR && Math.abs(z) < FAR)) { bad = true; if (first == null) first = new float[] {x, y, z}; }
            }
            if (!bad) continue;
            broken++;
            for (int v = from; v < to; v++) for (int i = 0; i < 12; i += 4) data.putFloat(base + v * size + i, 0);   // all corners in one point: nothing to draw
        }
        if (broken > 0) tell("shape", broken + " of " + (count + group - 1) / group + " at " + Arrays.toString(first));
        if (!RenderSystem.getModelViewMatrix().isFinite()) tell("view", "");
        for (float c : RenderSystem.getShaderColor()) if (!(Math.abs(c) < 100)) tell("color", Arrays.toString(RenderSystem.getShaderColor()));
    }

    private static void tell(String what, String more) {
        String who = current != null ? current.toString() : "no type";
        int n = seen.merge(what + who, 1, Integer::sum);
        if (n > 3 && n % 1000 != 0) return;
        LOG.warn("[Oathfall Mac] BROKEN {} (seen {} times): {}. Type: {}. From: {}", what, n, more, who, callers(2));
    }

    static String summary() { return draws + " draws, broken " + seen; }
}

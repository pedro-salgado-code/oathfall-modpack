package oathfall.trails;

import com.mojang.blaze3d.vertex.*;
import java.util.*;
import net.bettercombat.logic.WeaponRegistry;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.*;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.*;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.client.event.*;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.fml.ModLoadingContext;
import net.minecraftforge.fml.config.ModConfig;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;
import org.joml.Matrix4f;
import org.joml.Vector3f;

/** Remembers where each swinging blade was in the last moments, and draws a glowing band through those places. */
public final class Trails {
    private static final RenderType GLOW = RenderType.eyes(new ResourceLocation("oathfall_trails", "textures/trail.png"));
    /** Blocks per tick that the tip moves, seen from the body. Slower movement is drawing back or resting. */
    private static final double SLOWEST = 0.22;
    private static final int STEPS = 8, FULL_LIGHT = 0xF000F0;

    private record Spot(Vec3 base, Vec3 tip, Vec3 middle, double time) {}
    private static final class Band {
        final ArrayDeque<Spot> spots = new ArrayDeque<>();
        Colors.Pair color; Vec3 lastTip; double lastTime;
    }
    private static final Map<Player, Band[]> BANDS = new WeakHashMap<>();
    private static final Map<Player, Double> ATTACK_ENDS = new WeakHashMap<>();
    /** The view turn of this frame. Null while a shader pack draws shadows, when positions mean something else. */
    private static Matrix4f fromView;

    static void start() {
        ModLoadingContext.get().registerConfig(ModConfig.Type.CLIENT, Settings.SPEC);
        FMLJavaModLoadingContext.get().getModEventBus().addListener((RegisterClientReloadListenersEvent e) -> e.registerReloadListener(new Colors()));
        MinecraftForge.EVENT_BUS.addListener(Trails::stage);
    }

    private static double now() {
        Minecraft mc = Minecraft.getInstance();
        return mc.level.getGameTime() + (double) mc.getFrameTime();
    }

    public static void attackStarts(AbstractClientPlayer who, float ticks) {
        ATTACK_ENDS.put(who, now() + ticks);
    }

    public static void blade(AbstractClientPlayer who, ItemStack stack, ItemDisplayContext where, boolean left, PoseStack hand) {
        if (fromView == null || stack.isEmpty() || !Settings.ON.get()) return;
        Minecraft mc = Minecraft.getInstance();
        if (who != mc.player && !Settings.OTHERS.get()) return;
        Double end = ATTACK_ENDS.get(who);
        double now = now();
        if (end == null || now > end || WeaponRegistry.getAttributes(stack) == null) return;
        PoseStack p = new PoseStack();
        p.last().pose().set(hand.last().pose());
        mc.getItemRenderer().getModel(stack, who.level(), who, who.getId()).applyTransform(where, p, left);
        p.translate(-0.5F, -0.5F, -0.5F);
        Matrix4f m = new Matrix4f(fromView).mul(p.last().pose());
        Vec3 eye = mc.gameRenderer.getMainCamera().getPosition();
        float reach = Settings.REACH.get().floatValue();
        Vec3 base = at(m, 0.35F, eye), tip = at(m, 0.35F + 0.65F * reach, eye);
        Band b = BANDS.computeIfAbsent(who, x -> new Band[]{new Band(), new Band()})[left ? 1 : 0];
        if (b.lastTip != null && now <= b.lastTime) return;
        Vec3 body = who.getPosition(mc.getFrameTime()), fromBody = tip.subtract(body);
        boolean fast = b.lastTip != null && now - b.lastTime < 3 && fromBody.distanceTo(b.lastTip) / (now - b.lastTime) > SLOWEST;
        b.lastTip = fromBody;
        b.lastTime = now;
        if (!fast) return;
        b.color = Colors.of(stack);
        b.spots.addLast(new Spot(base, tip, body.add(0, who.getBbHeight() * 0.7, 0), now));
    }

    /** The picture of a weapon goes from the handle at the lower left to the tip at the upper right. */
    private static Vec3 at(Matrix4f m, float along, Vec3 eye) {
        Vector3f v = m.transformPosition(new Vector3f(along, along, 0.5F));
        return eye.add(v.x, v.y, v.z);
    }

    private static void stage(RenderLevelStageEvent e) {
        if (e.getStage() == RenderLevelStageEvent.Stage.AFTER_SKY) fromView = new Matrix4f(e.getPoseStack().last().pose()).invert();
        if (e.getStage() == RenderLevelStageEvent.Stage.AFTER_LEVEL) fromView = null;
        if (e.getStage() != RenderLevelStageEvent.Stage.AFTER_PARTICLES || BANDS.isEmpty()) return;
        double now = now(), life = Settings.SECONDS.get() * 20;
        MultiBufferSource.BufferSource out = Minecraft.getInstance().renderBuffers().bufferSource();
        VertexConsumer v = null;
        Matrix4f view = e.getPoseStack().last().pose();
        Vec3 eye = e.getCamera().getPosition();
        for (Band[] two : BANDS.values()) for (Band b : two) {
            while (!b.spots.isEmpty() && (now - b.spots.peekFirst().time > life || b.spots.peekFirst().time > now + 1)) b.spots.removeFirst();
            if (b.spots.size() < 2) continue;
            if (v == null) v = out.getBuffer(GLOW);
            draw(v, view, eye, new ArrayList<>(b.spots), b.color, now, life);
        }
        if (v != null) out.endBatch(GLOW);
    }

    private static void draw(VertexConsumer v, Matrix4f view, Vec3 eye, List<Spot> s, Colors.Pair color, double now, double life) {
        Spot before = s.get(0);
        for (int i = 0; i + 1 < s.size(); i++) {
            Spot a = s.get(Math.max(i - 1, 0)), b = s.get(i), c = s.get(i + 1), d = s.get(Math.min(i + 2, s.size() - 1));
            if (c.time - b.time > 3) { before = c; continue; }   // a new swing
            if (b.time - a.time > 3) a = b;
            if (d.time - c.time > 3) d = c;
            for (int k = 1; k <= STEPS; k++) {
                double t = k / (double) STEPS;
                Spot next = between(a, b, c, d, t);
                quad(v, view, eye, before, next, color, now, life);
                before = next;
            }
        }
    }

    private static Spot between(Spot a, Spot b, Spot c, Spot d, double t) {
        return new Spot(around(a.base, b.base, c.base, d.base, a, b, c, d, t), around(a.tip, b.tip, c.tip, d.tip, a, b, c, d, t), b.middle.lerp(c.middle, t), b.time + (c.time - b.time) * t);
    }

    /** A blade turns around the body, so the way between two pictures is an arc and not a straight cut. */
    private static Vec3 around(Vec3 a, Vec3 b, Vec3 c, Vec3 d, Spot sa, Spot sb, Spot sc, Spot sd, double t) {
        Vec3 e = a.subtract(sa.middle), f = b.subtract(sb.middle), g = c.subtract(sc.middle), h = d.subtract(sd.middle);
        Vec3 way = new Vec3(curve(e.x, f.x, g.x, h.x, t), curve(e.y, f.y, g.y, h.y, t), curve(e.z, f.z, g.z, h.z, t));
        double far = f.length() + (g.length() - f.length()) * t;
        return sb.middle.lerp(sc.middle, t).add(way.lengthSqr() < 0.01 ? way : way.normalize().scale(far));
    }

    private static double curve(double a, double b, double c, double d, double t) {
        return 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t);
    }

    private static void quad(VertexConsumer v, Matrix4f view, Vec3 eye, Spot from, Spot to, Colors.Pair color, double now, double life) {
        float a = (float) Math.min(1, (now - from.time) / life), b = (float) Math.min(1, (now - to.time) / life);
        // the older part gets thinner, so a swing looks like a crescent
        band(v, view, eye, from.base.lerp(from.tip, a * 0.85), from.tip, to.base.lerp(to.tip, b * 0.85), to.tip, a, b, color);
        band(v, view, eye, from.base.lerp(from.tip, 0.6 + a * 0.35), from.tip, to.base.lerp(to.tip, 0.6 + b * 0.35), to.tip, Math.min(a * 1.5F, 1), Math.min(b * 1.5F, 1), color);   // a hot edge
    }

    /** Both sides, because this kind of drawing shows a surface from the front only. */
    private static void band(VertexConsumer v, Matrix4f view, Vec3 eye, Vec3 base, Vec3 tip, Vec3 nextBase, Vec3 nextTip, float a, float b, Colors.Pair color) {
        corner(v, view, eye, base, a, 1, color); corner(v, view, eye, tip, a, 0, color);
        corner(v, view, eye, nextTip, b, 0, color); corner(v, view, eye, nextBase, b, 1, color);
        corner(v, view, eye, nextBase, b, 1, color); corner(v, view, eye, nextTip, b, 0, color);
        corner(v, view, eye, tip, a, 0, color); corner(v, view, eye, base, a, 1, color);
    }

    private static void corner(VertexConsumer v, Matrix4f view, Vec3 eye, Vec3 at, float age, float across, Colors.Pair color) {
        age = Math.min(Math.max(age, 0), 1);
        // the glow is added to the picture, so darker means more see-through; Bliss goes by the opacity instead
        float strength = (1 - age) * Settings.BRIGHTNESS.get().floatValue(), mix = Math.min(0.25F + age * 2, 1);
        int c = 0;
        for (int shift = 16; shift >= 0; shift -= 8) {
            float bright = color.bright() >> shift & 255, deep = color.deep() >> shift & 255;
            c = c << 8 | Math.min(255, (int) ((bright + (deep - bright) * mix) * strength));
        }
        v.vertex(view, (float) (at.x - eye.x), (float) (at.y - eye.y), (float) (at.z - eye.z)).color(c >> 16 & 255, c >> 8 & 255, c & 255, (int) (255 * Math.min(strength, 1)))
            .uv(age, across).overlayCoords(OverlayTexture.NO_OVERLAY).uv2(FULL_LIGHT).normal(0, 1, 0).endVertex();
    }
}

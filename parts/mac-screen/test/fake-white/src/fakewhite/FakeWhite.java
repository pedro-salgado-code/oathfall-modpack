package fakewhite;

import com.mojang.blaze3d.platform.GlStateManager;
import net.minecraft.client.Minecraft;
import net.minecraft.world.effect.MobEffects;
import net.minecraftforge.client.event.RenderLevelStageEvent;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.fml.common.Mod;
import org.lwjgl.opengl.GL11;
import spmovesets.spmovesets.client.fx.FxLights;

/** Test only. Luck adds a broken fruit light, bad luck paints the world white after the particles, Hero of the Village turns the fruit light on again.
 * Dolphin's Grace draws one huge white shape over the world, Conduit Power the same shape with broken corners. */
@Mod("fake_white")
public final class FakeWhite {
    public FakeWhite() {
        MinecraftForge.EVENT_BUS.addListener((RenderLevelStageEvent e) -> {
            var p = Minecraft.getInstance().player;
            if (e.getStage() == RenderLevelStageEvent.Stage.AFTER_SKY) {
                if (p.hasEffect(MobEffects.HERO_OF_THE_VILLAGE)) FxLights.enabled = true;
                if (p.hasEffect(MobEffects.LUCK)) FxLights.add(p.getX(), p.getY(), p.getZ() + 2, 1, 1, 1, Float.NaN, 6);
            }
            if (e.getStage() == RenderLevelStageEvent.Stage.AFTER_PARTICLES && p.hasEffect(MobEffects.UNLUCK)) {
                GlStateManager._clearColor(1, 1, 1, 1);
                GL11.glClear(GL11.GL_COLOR_BUFFER_BIT);
            }
            if (e.getStage() == RenderLevelStageEvent.Stage.AFTER_PARTICLES && (p.hasEffect(MobEffects.DOLPHINS_GRACE) || p.hasEffect(MobEffects.CONDUIT_POWER))) {
                float far = p.hasEffect(MobEffects.CONDUIT_POWER) ? Float.NaN : 50;
                var buffers = Minecraft.getInstance().renderBuffers().bufferSource();
                var out = buffers.getBuffer(net.minecraft.client.renderer.RenderType.lightning());
                var m = new org.joml.Matrix4f();
                var c = e.getCamera();
                var at = new org.joml.Vector3f(c.getLookVector());
                var l = c.getLeftVector(); var u = c.getUpVector();
                m.set(e.getPoseStack().last().pose());
                for (int pass = 0; pass < 4; pass++) for (int[] k : new int[][] {{1, 1}, {1, -1}, {-1, -1}, {-1, 1}, {-1, 1}, {-1, -1}, {1, -1}, {1, 1}})
                    out.vertex(m, at.x + (l.x() * k[0] + u.x() * k[1]) * far, at.y + (l.y() * k[0] + u.y() * k[1]) * far, at.z + (l.z() * k[0] + u.z() * k[1]) * far).color(255, 255, 255, 255).endVertex();
                buffers.endBatch();
            }
        });
    }
}

package fakewhite;

import com.mojang.blaze3d.platform.GlStateManager;
import net.minecraft.client.Minecraft;
import net.minecraft.world.effect.MobEffects;
import net.minecraftforge.client.event.RenderLevelStageEvent;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.fml.common.Mod;
import org.lwjgl.opengl.GL11;
import spmovesets.spmovesets.client.fx.FxLights;

/** Test only. Luck adds a broken fruit light, bad luck paints the world white after the particles, Hero of the Village turns the fruit light on again. */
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
        });
    }
}

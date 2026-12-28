package oathfall.gibs.mixin;

import com.github.L_Ender.lionfishapi.client.model.tools.AdvancedModelBox;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.blaze3d.vertex.PoseStack.Pose;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Invoker;

@Mixin(
   value = {AdvancedModelBox.class},
   remap = false
)
public interface AdvancedModelBoxInvoker {
   @Invoker("doRender")
   void oathfall$invokeDoRender(Pose var1, VertexConsumer var2, int var3, int var4, float var5, float var6, float var7, float var8);
}

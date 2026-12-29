package oathfall.fruits.mixin;

import com.mojang.blaze3d.platform.InputConstants;
import net.combatroll.client.Keybindings;
import net.combatroll.forge.client.ForgeClientModEvents;
import net.minecraft.client.KeyMapping;
import net.minecraftforge.client.event.RegisterKeyMappingsEvent;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** The roll's key (R) is free again and not in the controls list. */
@Mixin(value = ForgeClientModEvents.class, remap = false)
public class RollKeyOffMixin {
  @Inject(method = "registerKeys", at = @At("HEAD"), cancellable = true)
  private static void oathfall$free(RegisterKeyMappingsEvent event, CallbackInfo ci) {
    Keybindings.all.forEach(key -> key.setKey(InputConstants.UNKNOWN));
    KeyMapping.resetMapping();
    ci.cancel();
  }
}

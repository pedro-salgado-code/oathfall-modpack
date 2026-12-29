package oathfall.fruits.mixin;

import net.minecraft.world.item.ItemStack;
import net.minecraftforge.registries.ForgeRegistries;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Reforged Armors redraws everything made of a vanilla armor material, so the Races mod's sets all looked like plain iron. Now only vanilla armor. */
@Pseudo
@Mixin(targets = "com.hydrateam.reforgedarmors.client.ReforgedArmorClient", remap = false)
public class OwnArmorLookMixin {
  @Inject(method = "isSupported", at = @At("HEAD"), cancellable = true, remap = false)
  private static void onlyVanilla(ItemStack stack, CallbackInfoReturnable<Boolean> result) {
    var id = ForgeRegistries.ITEMS.getKey(stack.getItem());
    if (id == null || !id.getNamespace().equals("minecraft")) result.setReturnValue(false);
  }
}

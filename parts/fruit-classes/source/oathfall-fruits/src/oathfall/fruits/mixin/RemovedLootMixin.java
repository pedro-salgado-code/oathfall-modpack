package oathfall.fruits.mixin;

import it.unimi.dsi.fastutil.objects.ObjectArrayList;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.common.ForgeHooks;
import oathfall.fruits.Removed;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Every loot list passes here, after all mods have added to it. */
@Mixin(value = ForgeHooks.class, remap = false)
public class RemovedLootMixin {
  @Inject(method = "modifyLoot(Lnet/minecraft/resources/ResourceLocation;Lit/unimi/dsi/fastutil/objects/ObjectArrayList;Lnet/minecraft/world/level/storage/loot/LootContext;)Lit/unimi/dsi/fastutil/objects/ObjectArrayList;", at = @At("RETURN"))
  private static void oathfall$takeOut(CallbackInfoReturnable<ObjectArrayList<ItemStack>> cir) {
    cir.getReturnValue().removeIf(Removed::is);
  }
}

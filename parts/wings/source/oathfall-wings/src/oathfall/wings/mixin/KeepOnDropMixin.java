package oathfall.wings.mixin;

import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import oathfall.wings.OathfallWings;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/** Dropping everything skips empty slots, so on death wings count as empty and stay where they are. */
@Mixin(value = Inventory.class, remap = false)
public class KeepOnDropMixin {
  @Shadow @Final public Player f_35978_;

  @Redirect(method = "m_36071_()V", at = @At(value = "INVOKE", target = "Lnet/minecraft/world/item/ItemStack;m_41619_()Z"))
  private boolean oathfall$skipWings(ItemStack stack) {
    return stack.m_41619_() || f_35978_.m_21224_() && OathfallWings.isKept(stack);
  }
}

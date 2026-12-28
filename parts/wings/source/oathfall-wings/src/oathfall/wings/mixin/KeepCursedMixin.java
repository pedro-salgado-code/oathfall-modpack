package oathfall.wings.mixin;

import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.enchantment.EnchantmentHelper;
import oathfall.wings.OathfallWings;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/** The Curse of Vanishing destroys carried items on death. Wings stay, as Curios already does for worn ones. */
@Mixin(value = Player.class, remap = false)
public class KeepCursedMixin {
  @Redirect(method = "m_36345_()V", at = @At(value = "INVOKE", target = "Lnet/minecraft/world/item/enchantment/EnchantmentHelper;m_44924_(Lnet/minecraft/world/item/ItemStack;)Z"))
  private boolean oathfall$spareWings(ItemStack stack) {
    return EnchantmentHelper.m_44924_(stack) && !OathfallWings.isKept(stack);
  }
}

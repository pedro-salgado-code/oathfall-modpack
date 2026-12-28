package oathfall.totem.mixin;

import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;
import top.theillusivec4.curios.api.CuriosApi;
import top.theillusivec4.curios.api.SlotResult;

/**
 * On a deadly hit the game looks for a totem in the main hand, then in the off hand.
 * When neither has one, it gets the worn totem as if it were in the off hand, and does the rest itself:
 * uses it up, heals, gives the effects, counts it and shows the animation.
 */
@Mixin(value = LivingEntity.class, remap = false)
public class WornTotemMixin {
  @Redirect(method = "m_21262_(Lnet/minecraft/world/damagesource/DamageSource;)Z",
      at = @At(value = "INVOKE", target = "Lnet/minecraft/world/entity/LivingEntity;m_21120_(Lnet/minecraft/world/InteractionHand;)Lnet/minecraft/world/item/ItemStack;"))
  private ItemStack oathfall$wornTotem(LivingEntity self, InteractionHand hand) {
    ItemStack held = self.m_21120_(hand);
    if (hand != InteractionHand.OFF_HAND || held.m_150930_(Items.f_42747_)) return held;
    return CuriosApi.getCuriosInventory(self).resolve()
        .flatMap(worn -> worn.findFirstCurio(Items.f_42747_)).map(SlotResult::stack).orElse(held);
  }
}

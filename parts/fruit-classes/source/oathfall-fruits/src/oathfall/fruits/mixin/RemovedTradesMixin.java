package oathfall.fruits.mixin;

import net.minecraft.world.entity.npc.AbstractVillager;
import net.minecraft.world.item.trading.MerchantOffers;
import oathfall.fruits.Removed;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Villagers and traders (also in Easy Villagers' blocks) get their offers here. m_35277_ is addOffersFromItemListings. */
@Mixin(AbstractVillager.class)
public class RemovedTradesMixin {
  @Inject(method = "m_35277_", at = @At("TAIL"), remap = false)
  private void oathfall$takeOut(MerchantOffers offers, net.minecraft.world.entity.npc.VillagerTrades.ItemListing[] listings, int count, CallbackInfo ci) {
    offers.removeIf(offer -> Removed.is(offer.getResult()));
  }
}

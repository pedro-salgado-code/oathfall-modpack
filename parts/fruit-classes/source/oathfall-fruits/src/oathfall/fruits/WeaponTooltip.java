package oathfall.fruits;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.event.entity.player.ItemTooltipEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.registries.ForgeRegistries;

/** Every weapon says what it does for the fruit. */
@Mod.EventBusSubscriber(modid = "oathfall_fruits", value = Dist.CLIENT)
public class WeaponTooltip {
  @SubscribeEvent
  public static void onTooltip(ItemTooltipEvent event) {
    FruitArsenal.line(event);
    FruitArmor.trim(event);
    if (!OathfallFruits.isWeapon(event.getItemStack())) return;
    long percent = Math.round((OathfallFruits.itemFactor(event.getItemStack()) - 1) * 100);
    var lines = event.getToolTip();
    // Simply Swords' own tooltip window only shows what comes right after the name
    boolean fancy = "simplyswords".equals(ForgeRegistries.ITEMS.getKey(event.getItemStack().getItem()).getNamespace());
    lines.add(fancy ? Math.min(1, lines.size()) : lines.size(), Component.translatable("oathfall_fruits.weapon", percent).withStyle(ChatFormatting.GOLD));
  }
}

package oathfall.wings;

import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.TagKey;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.fml.common.Mod;
import top.theillusivec4.curios.api.event.DropRulesEvent;
import top.theillusivec4.curios.api.type.capability.ICurio.DropRule;

/**
 * Wings never leave the dead player: the mixins leave them in the inventory and Curios leaves them in its slots.
 * They are never dropped, so a corpse cannot hold a second pair, and the game saves them if someone quits while dead.
 */
@Mod("oathfall_wings")
public class OathfallWings {
  private static final TagKey<Item> KEPT = TagKey.m_203882_(Registries.f_256913_, new ResourceLocation("oathfall", "kept_wings"));

  public OathfallWings() {
    MinecraftForge.EVENT_BUS.addListener(OathfallWings::keepWorn);
    MinecraftForge.EVENT_BUS.addListener(OathfallWings::giveBack);
  }

  public static boolean isKept(ItemStack stack) {
    return stack.m_204117_(KEPT);
  }

  private static void keepWorn(DropRulesEvent event) {
    if (event.getEntity() instanceof Player) event.addOverride(OathfallWings::isKept, DropRule.ALWAYS_KEEP);
  }

  /** Curios moves its own slots to the respawned player, the game does not do that for the inventory. */
  private static void giveBack(PlayerEvent.Clone event) {
    if (!event.isWasDeath()) return;
    Inventory before = event.getOriginal().m_150109_(), after = event.getEntity().m_150109_();
    for (int slot = 0; slot < before.m_6643_(); slot++) {
      ItemStack wings = before.m_8020_(slot);
      if (!isKept(wings) || after.m_8020_(slot) == wings) continue;
      if (after.m_8020_(slot).m_41619_()) after.m_6836_(slot, wings);
      else after.m_150079_(wings);
    }
  }
}

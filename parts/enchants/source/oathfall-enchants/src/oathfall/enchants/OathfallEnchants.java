package oathfall.enchants;

import java.util.EnumMap;
import java.util.Map;
import net.combatroll.api.event.ServerSideRollEvents;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.enchantment.Enchantment;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.fml.ModLoadingContext;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.config.ModConfig;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

@Mod(OathfallEnchants.ID)
public class OathfallEnchants {
  static final String ID = "oathfall_enchants";
  private static final Map<Power, RegistryObject<Enchantment>> ENCHANTMENTS = new EnumMap<>(Power.class);

  public OathfallEnchants() {
    DeferredRegister<Enchantment> register = DeferredRegister.create(ForgeRegistries.ENCHANTMENTS, ID);
    for (Power p : Power.values()) ENCHANTMENTS.put(p, register.register(p.name().toLowerCase(java.util.Locale.ROOT), () -> new PowerEnchantment(p)));
    register.register(FMLJavaModLoadingContext.get().getModEventBus());
    ModLoadingContext.get().registerConfig(ModConfig.Type.COMMON, Numbers.SPEC);
    MinecraftForge.EVENT_BUS.register(Fights.class);
    ServerSideRollEvents.PLAYER_START_ROLLING.register((player, direction) -> Fights.rolled(player));
  }

  static boolean has(ItemStack stack, Power power) {
    return !stack.isEmpty() && stack.getEnchantmentLevel(ENCHANTMENTS.get(power).get()) > 0;
  }

  /** The weapon power on this item, or null. */
  static Power weaponPower(ItemStack stack) {
    if (stack.isEmpty() || !stack.isEnchanted()) return null;
    for (Power p : Power.values()) if (p.isForWeapons() && has(stack, p)) return p;
    return null;
  }
}

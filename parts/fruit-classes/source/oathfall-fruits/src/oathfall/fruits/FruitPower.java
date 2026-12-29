package oathfall.fruits;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.RangedAttribute;
import net.minecraft.server.level.ServerPlayer;
import net.minecraftforge.event.entity.EntityAttributeModificationEvent;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;
import spmovesets.spmovesets.movesets.FruitUtils;

/**
 * The stats that gear raises to make fruit moves hit harder: fruit_power for every fruit, and one such as pyro_power for each.
 * All are 1 for a player without gear, so an item adds a share with "multiply_base".
 */
public final class FruitPower {
  public static final List<String> FRUITS = List.of("nowy", "pyro", "lectro", "nebu", "zyra", "atsu", "ope", "sonna", "nita", "vita", "fryda", "goddy", "darky");
  public static final String ANY = "fruit";

  private static final DeferredRegister<Attribute> REGISTER = DeferredRegister.create(ForgeRegistries.ATTRIBUTES, "oathfall_fruits");
  private static final Map<String, RegistryObject<Attribute>> POWERS = new LinkedHashMap<>();

  static {
    add(ANY);
    FRUITS.forEach(FruitPower::add);
  }

  private static void add(String name) {
    POWERS.put(name, REGISTER.register(name + "_power", () -> new RangedAttribute("attribute.oathfall_fruits." + name + "_power", 1, 0, 100).setSyncable(true)));
  }

  static void register(IEventBus bus) {
    REGISTER.register(bus);
    bus.addListener((EntityAttributeModificationEvent event) -> POWERS.values().forEach(power -> event.add(EntityType.PLAYER, power.get())));
  }

  public static String id(String name) {
    return new ResourceLocation("oathfall_fruits", name + "_power").toString();
  }

  /** What the player's gear multiplies the moves of the fruit they have by. */
  static double of(ServerPlayer player) {
    String fruit = FruitUtils.getPlayerFruitType(player);
    RegistryObject<Attribute> own = fruit == null ? null : POWERS.get(fruit.toLowerCase(Locale.ROOT));
    return player.getAttributeValue(POWERS.get(ANY).get()) * (own == null ? 1 : player.getAttributeValue(own.get()));
  }
}

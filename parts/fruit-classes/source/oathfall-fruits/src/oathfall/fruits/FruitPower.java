package oathfall.fruits;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.RangedAttribute;
import net.minecraft.world.entity.player.Player;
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

  /** Move haste shortens the wait for every move, charge speed fills the energy faster. Both come from skill points. */
  private static final String HASTE = "move_haste", CHARGE = "charge_speed";
  /** Not a stat: tells the player's own game how many awakenings to mark in the move column. */
  private static final String AWAKENINGS = "awakenings";

  static {
    for (String name : List.of(HASTE, CHARGE, AWAKENINGS))
      POWERS.put(name, REGISTER.register(name, () -> new RangedAttribute("attribute.oathfall_fruits." + name, name.equals(AWAKENINGS) ? 0 : 1, 0, 100).setSyncable(true)));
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

  static double quickness(Player player) {
    return Math.max(0.1, player.getAttributeValue(POWERS.get(HASTE).get()));
  }

  public static double chargeSpeed(Player player) {
    return player.getAttributeValue(POWERS.get(CHARGE).get());
  }

  /** The number of awakenings as the player's own game knows it. */
  public static int shownAwakenings(Player player) {
    return (int) player.getAttributeValue(POWERS.get(AWAKENINGS).get());
  }

  static void showAwakenings(ServerPlayer player, int count) {
    var shown = player.getAttribute(POWERS.get(AWAKENINGS).get());
    if (shown.getBaseValue() != count) shown.setBaseValue(count);
  }

  /** What the player's gear multiplies the moves of the fruit they have by. */
  static double of(ServerPlayer player) {
    String fruit = FruitUtils.getPlayerFruitType(player);
    RegistryObject<Attribute> own = fruit == null ? null : POWERS.get(fruit.toLowerCase(Locale.ROOT));
    return player.getAttributeValue(POWERS.get(ANY).get()) * (own == null ? 1 : player.getAttributeValue(own.get()));
  }
}

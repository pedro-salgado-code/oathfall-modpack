package oathfall.fruits;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Predicate;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.npc.AbstractVillager;
import net.minecraft.world.item.Item;
import net.minecraftforge.client.settings.IKeyConflictContext;
import net.minecraftforge.client.settings.KeyConflictContext;
import net.minecraftforge.registries.ForgeRegistries;

/**
 * When a key works at all. Forge gives a key press only to the actions whose situation is true, so actions that share a
 * key in different situations never answer together. balance/keybindings.py says which action has which.
 */
enum KeyWhen implements IKeyConflictContext {
  WORLD(s -> !s.menu),
  MENU(s -> s.menu),
  /** Riding a saint's dragon, and not. The second one also in menus, because G closes the accessories. */
  DRAGON(s -> !s.menu && s.dragon()),
  NO_DRAGON(s -> !s.dragon()),
  VILLAGER(s -> !s.menu && s.villager),
  NO_VILLAGER(s -> !s.menu && !s.villager),
  /** What C does: the dragon you ride, another mount, a dragon sword in the hand, or else a worn relic. */
  SAINTS(s -> !s.menu && (s.dragon() || !s.otherMount() && s.hand.equals("saintsdragons"))),
  ARBORIX(s -> !s.menu && s.mount.equals("monsterexpansion")),
  LINDWORM(s -> !s.menu && s.mount.equals("threateningly_mobs")),
  WORN_ITEM(s -> !s.menu && !s.dragon() && !s.otherMount() && !s.hand.equals("saintsdragons")),
  /** Bites or claws while riding; on foot it switches the double jump of the dragonlord armor. */
  SAINTS_MELEE(s -> !s.menu && (s.dragon() || s.feet.equals("saintsdragons"))),
  CATACLYSM_HELMET(s -> !s.menu && !s.dragon() && s.head.equals("cataclysm")),
  LEGENDARY_HELMET(s -> !s.menu && !s.dragon() && s.head.equals("legendary_monsters")),
  CATACLYSM_CHEST(s -> !s.menu && !s.mount.equals("legendary_monsters") && s.chest.equals("cataclysm")),
  LEGENDARY_CHEST(s -> !s.menu && (s.mount.equals("legendary_monsters") || s.chest.equals("legendary_monsters"))),
  CATACLYSM_BOOTS(s -> !s.menu && !s.dragon() && s.feet.equals("cataclysm")),
  LEGENDARY_BOOTS(s -> !s.menu && !s.dragon() && s.feet.equals("legendary_monsters")),
  WARDEN_WINGS(s -> !s.menu && s.chest.equals("deeperdarker")),
  NO_WARDEN_WINGS(s -> !s.menu && !s.chest.equals("deeperdarker"));

  /** Everything the situations look at. Mounts, hands and armor are the mod they come from, "" for nothing. */
  private record Situation(boolean menu, boolean villager, String mount, String hand, String head, String chest, String feet) {
    static Situation now() {
      Minecraft game = Minecraft.getInstance();
      LocalPlayer player = game.player;
      if (player == null) return new Situation(game.screen != null, false, "", "", "", "", "");
      Entity mount = player.getVehicle();
      return new Situation(game.screen != null,
          game.crosshairPickEntity instanceof AbstractVillager,
          mount == null ? "" : ForgeRegistries.ENTITY_TYPES.getKey(mount.getType()).getNamespace(),
          mod(player.getMainHandItem().getItem()), worn(player, EquipmentSlot.HEAD), worn(player, EquipmentSlot.CHEST),
          worn(player, EquipmentSlot.FEET));
    }

    boolean dragon() { return mount.equals("saintsdragons"); }

    boolean otherMount() { return mount.equals("monsterexpansion") || mount.equals("threateningly_mobs"); }

    private static String worn(LocalPlayer player, EquipmentSlot slot) { return mod(player.getItemBySlot(slot).getItem()); }

    private static String mod(Item item) { return ForgeRegistries.ITEMS.getKey(item).getNamespace(); }
  }

  /** One of each kind that the situations tell apart, to find out which two can be true together. */
  private static final List<Situation> ALL = new ArrayList<>();

  static {
    String[] mods = {"", "saintsdragons", "deeperdarker", "cataclysm", "legendary_monsters"};
    String[] mounts = {"", "saintsdragons", "monsterexpansion", "threateningly_mobs", "legendary_monsters"};
    for (boolean menu : new boolean[] {false, true}) for (boolean villager : new boolean[] {false, true})
      for (String mount : mounts) for (String hand : mods) for (String head : mods) for (String chest : mods) for (String feet : mods)
        ALL.add(new Situation(menu, villager, mount, hand, head, chest, feet));
  }

  private final Predicate<Situation> test;

  KeyWhen(Predicate<Situation> test) { this.test = test; }

  @Override
  public boolean isActive() { return test.test(Situation.now()); }

  @Override
  public boolean conflicts(IKeyConflictContext other) {
    if (other instanceof KeyWhen when) return ALL.stream().anyMatch(s -> test.test(s) && when.test.test(s));
    if (other == KeyConflictContext.GUI) return this != WORLD;
    return other != KeyConflictContext.IN_GAME || this != MENU;
  }
}

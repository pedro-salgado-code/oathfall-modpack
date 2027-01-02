package eprobe;
import java.lang.reflect.*; import java.util.*;
import net.minecraft.commands.Commands; import net.minecraft.core.registries.BuiltInRegistries; import net.minecraft.nbt.CompoundTag; import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation; import net.minecraft.server.level.*; import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.*; import net.minecraft.world.entity.npc.*; import net.minecraft.world.entity.player.Player; import net.minecraft.world.inventory.*; import net.minecraft.world.item.*; import net.minecraft.world.item.enchantment.*; import net.minecraft.world.item.trading.MerchantOffer;
import net.minecraft.world.level.storage.loot.*; import net.minecraft.world.level.storage.loot.parameters.*; import net.minecraft.world.phys.Vec3;
import net.minecraftforge.common.MinecraftForge; import net.minecraftforge.common.util.FakePlayer; import net.minecraftforge.common.util.FakePlayerFactory; import net.minecraftforge.event.RegisterCommandsEvent; import net.minecraftforge.fml.common.Mod;

@Mod("eprobe")
public class EProbe {
  static final List<String> USELESS = List.of("spell_power:spell_power","spell_power:sunfire","spell_power:soulfrost","spell_power:energize","spell_power:haste","spell_power:critical_chance","spell_power:critical_damage","more_rpg_classes:typhoon","more_rpg_classes:stonebloom","spell_engine:spell_infinity");
  static StringBuilder o;
  static void p(Object s) { o.append(s).append('\n'); }
  static String id(Enchantment e) { return BuiltInRegistries.ENCHANTMENT.getKey(e).toString(); }
  static Enchantment e(String id) { return BuiltInRegistries.ENCHANTMENT.get(new ResourceLocation(id)); }
  static ItemStack item(String id) { Item i = BuiltInRegistries.ITEM.get(new ResourceLocation(id)); if (i == Items.AIR) throw new RuntimeException("no item " + id); return new ItemStack(i); }
  public EProbe() { MinecraftForge.EVENT_BUS.addListener((RegisterCommandsEvent ev) -> {
    for (String what : List.of("state","sources","gear","owned"))
      ev.getDispatcher().register(Commands.literal("ep").then(Commands.literal(what).executes(c -> run(c.getSource().getLevel(), what))));
    for (boolean on : new boolean[]{true,false})
      ev.getDispatcher().register(Commands.literal("ep").then(Commands.literal(on ? "on" : "off").executes(c -> { for (String s : USELESS) try { Enchantment x = e(s); Object cfg = x.getClass().getMethod("config").invoke(x); cfg.getClass().getField("enabled").setBoolean(cfg, on); } catch (Exception ex) { throw new RuntimeException(ex); } return 1; })));
  }); }
  static int run(ServerLevel l, String what) {
    o = new StringBuilder();
    try { switch (what) { case "state" -> state(); case "sources" -> sources(l); case "gear" -> gear(l); case "owned" -> owned(l); } }
    catch (Throwable t) { java.io.StringWriter w = new java.io.StringWriter(); t.printStackTrace(new java.io.PrintWriter(w)); p(w); }
    try { java.nio.file.Files.writeString(java.nio.file.Path.of("ep.txt"), o); } catch (Exception ex) { throw new RuntimeException(ex); }
    return 1;
  }
  static void state() { for (Enchantment x : BuiltInRegistries.ENCHANTMENT) p(id(x) + " table=" + x.isDiscoverable() + " trade=" + x.isTradeable() + " max=" + x.getMaxLevel() + " treasure=" + x.isTreasureOnly()); }
  static void count(Map<String,Integer> m, ItemStack s) { for (Enchantment x : EnchantmentHelper.getEnchantments(s).keySet()) m.merge(id(x), 1, Integer::sum); }
  static void report(String name, Map<String,Integer> m, int n) {
    int bad = 0; Map<String,Integer> b = new TreeMap<>(); for (String s : USELESS) if (m.containsKey(s)) { bad += m.get(s); b.put(s, m.get(s)); }
    p(name + ": " + n + " rolls, useless " + bad + " of " + m.values().stream().mapToInt(i -> i).sum() + " " + b + " | magic_protection " + m.getOrDefault("spell_power:magic_protection", 0) + " incendiary " + m.getOrDefault("azurelib:incendiaryenchantment", 0));
  }
  static void sources(ServerLevel l) throws Exception {
    RandomSource r = RandomSource.create(7);
    for (String s : List.of("minecraft:book","minecraft:diamond_sword","minecraft:bow","minecraft:diamond_chestplate","paladins:netherite_claymore","paladins:paladin_armor_chest")) {
      Map<String,Integer> m = new HashMap<>();
      for (int i = 0; i < 2000; i++) { ItemStack out = EnchantmentHelper.enchantItem(r, item(s), 1 + r.nextInt(50), i % 2 == 0); count(m, out); }
      report("table " + s, m, 2000);
    }
    for (String s : List.of("minecraft:book","minecraft:diamond_sword","paladins:netherite_claymore","paladins:paladin_armor_chest")) { // infuser
      Map<String,Integer> m = new HashMap<>(); Method f = Class.forName("fuzs.enchantinginfuser.util.EnchantmentUtil").getMethod("getAvailableEnchantments", ItemStack.class, boolean.class, boolean.class, boolean.class, boolean.class, boolean.class);
      for (boolean anvil : new boolean[]{true,false}) for (Object x : (List<?>) f.invoke(null, item(s), anvil, true, false, false, true)) m.merge(id((Enchantment) x), 1, Integer::sum);
      report("infuser " + s, m, 2);
    }
    Villager v = new Villager(EntityType.VILLAGER, l); Map<String,Integer> m = new HashMap<>(); int n = 0;
    for (var levels : VillagerTrades.TRADES.get(VillagerProfession.LIBRARIAN).values()) for (var listing : levels) for (int i = 0; i < 1000; i++) { MerchantOffer of = listing.getOffer(v, r); if (of != null) { count(m, of.getResult()); n++; } }
    report("librarian", m, n);
    for (VillagerProfession prof : List.of(VillagerProfession.ARMORER, VillagerProfession.WEAPONSMITH, VillagerProfession.FLETCHER, VillagerProfession.TOOLSMITH)) { m = new HashMap<>(); n = 0;
      for (var levels : VillagerTrades.TRADES.get(prof).values()) for (var listing : levels) for (int i = 0; i < 100; i++) { MerchantOffer of = listing.getOffer(v, r); if (of != null) { count(m, of.getResult()); n++; } }
      report(prof.name(), m, n); }
    m = new HashMap<>(); n = 0; int tables = 0, failed = 0; Map<String,Integer> from = new TreeMap<>(); long end = System.currentTimeMillis() + 45000;
    LootParams chest = new LootParams.Builder(l).withParameter(LootContextParams.ORIGIN, Vec3.ZERO).create(LootContextParamSets.CHEST);
    for (ResourceLocation t : l.getServer().getLootData().getKeys(LootDataType.TABLE)) {
      if (!t.getPath().contains("chest") && !t.getPath().contains("gameplay") || t.getPath().contains("shipwreck_map") || t.getPath().contains("underwater_ruin") || System.currentTimeMillis() > end) continue;
      LootTable table = l.getServer().getLootData().getLootTable(t); if (table.getParamSet() != LootContextParamSets.CHEST) continue; tables++;
      long one = System.currentTimeMillis() + 300;
      for (int i = 0; i < 40 && System.currentTimeMillis() < one; i++) try { for (ItemStack s : table.getRandomItems(chest, r.nextLong())) { Map<String,Integer> k = new HashMap<>(); count(k, s); for (var q : k.entrySet()) { m.merge(q.getKey(), q.getValue(), Integer::sum); if (USELESS.contains(q.getKey())) from.merge(t.toString(), 1, Integer::sum); } } n++; } catch (Exception ex) { failed++; }
    }
    report("chests, " + tables + " tables, failed " + failed, m, n); p("chest tables that gave one: " + from.size());
  }
  static double power(ServerLevel l, ItemStack hand, ItemStack chest) throws Exception {
    FakePlayer f = new FakePlayer(l, new com.mojang.authlib.GameProfile(UUID.randomUUID(), "probe"));
    f.setItemSlot(EquipmentSlot.MAINHAND, hand); f.setItemSlot(EquipmentSlot.CHEST, chest);
    f.getAttributes().addTransientAttributeModifiers(hand.getAttributeModifiers(EquipmentSlot.MAINHAND)); f.getAttributes().addTransientAttributeModifiers(chest.getAttributeModifiers(EquipmentSlot.CHEST));
    Method g = Class.forName("oathfall.fruits.OathfallFruits").getDeclaredMethod("gearPower", ServerPlayer.class); g.setAccessible(true);
    double gear = (double) g.invoke(null, f); Method fp = Class.forName("oathfall.fruits.FruitPower").getDeclaredMethod("of", ServerPlayer.class); fp.setAccessible(true);
    // and a real hit of a move, through every mod that changes damage
    Mob golem = EntityType.IRON_GOLEM.create(l); golem.setPos(0, 100, 0);
    float before = golem.getHealth(); golem.hurt(new net.minecraft.world.damagesource.DamageSource(l.registryAccess().registryOrThrow(net.minecraft.core.registries.Registries.DAMAGE_TYPE).getHolderOrThrow(net.minecraft.world.damagesource.DamageTypes.GENERIC), f), 3);
    return Math.rint(gear * 1000) * 1000 + Math.round(((Number) fp.invoke(null, f)).doubleValue() * 100) + (before - golem.getHealth()) / 1000;
  }
  static String show(double d) { double gear = Math.floor(d) ; double g = Math.round(d / 1000) / 1000.0; double hit = (d - Math.floor(d)) * 1000; return "power " + g + " hit " + Math.round(hit * 100) / 100.0; }
  static void gear(ServerLevel l) throws Exception {
    for (String w : List.of("paladins:netherite_claymore","minecraft:bow","spmovesets:katana_niebla")) {
      p(w + " plain: " + show(power(l, item(w), item("paladins:paladin_armor_chest"))));
      for (String s : USELESS) { ItemStack h = item(w), c = item("paladins:paladin_armor_chest"); h.enchant(e(s), 5); c.enchant(e(s), 5); p("  " + s + " 5: " + show(power(l, h, c))); }
      for (String s : List.of("minecraft:sharpness","minecraft:power")) { ItemStack h = item(w); h.enchant(e(s), 5); p("  control " + s + " 5: " + show(power(l, h, item("paladins:paladin_armor_chest")))); }
    }
  }
  static void owned(ServerLevel l) throws Exception {
    FakePlayer f = FakePlayerFactory.getMinecraft(l); f.getAbilities().instabuild = false; f.experienceLevel = 100;
    ItemStack s = item("paladins:netherite_claymore"); for (String u : USELESS) s.enchant(e(u), 5); s.enchant(Enchantments.SHARPNESS, 3);
    ItemStack back = ItemStack.of(s.save(new CompoundTag())); p("saved and loaded keeps " + EnchantmentHelper.getEnchantments(back).size() + " of 11, same: " + ItemStack.matches(s, back));
    ItemStack book = new ItemStack(Items.ENCHANTED_BOOK); EnchantedBookItem.addEnchantment(book, new EnchantmentInstance(Enchantments.UNBREAKING, 3));
    p("anvil + Unbreaking book: " + anvil(f, back.copy(), book));
    ItemStack worn = back.copy(); worn.setDamageValue(500); p("anvil + netherite (repair): " + anvil(f, worn, new ItemStack(Items.NETHERITE_INGOT, 4)));
    ItemStack sun = new ItemStack(Items.ENCHANTED_BOOK); EnchantedBookItem.addEnchantment(sun, new EnchantmentInstance(e("spell_power:spell_power"), 3));
    p("anvil claymore + Spell Power book: " + anvil(f, item("paladins:netherite_claymore"), sun)); p("anvil two Spell Power books: " + anvil(f, sun.copy(), sun.copy()));
    Method set = Class.forName("fuzs.enchantinginfuser.util.EnchantmentUtil").getMethod("setNewEnchantments", ItemStack.class, Map.class, boolean.class);
    p("infuser adds Looting: " + EnchantmentHelper.getEnchantments((ItemStack) set.invoke(null, back.copy(), new HashMap<>(Map.of(Enchantments.MOB_LOOTING, 2)), true)).size() + " enchantments, 12 expected");
  }
  static String anvil(FakePlayer f, ItemStack a, ItemStack b) { AnvilMenu m = new AnvilMenu(1, f.getInventory()); m.getSlot(0).set(a); m.getSlot(1).set(b); ItemStack r = m.getSlot(2).getItem(); Map<String,Integer> t = new TreeMap<>(); EnchantmentHelper.getEnchantments(r).forEach((x, i) -> t.put(id(x), i)); return r.isEmpty() ? "nothing" : r + " damage " + r.getDamageValue() + " " + t; }
}

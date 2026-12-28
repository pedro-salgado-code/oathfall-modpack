package bossfight;

import com.mojang.brigadier.arguments.IntegerArgumentType;
import java.lang.reflect.Field;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.Util;
import net.minecraft.commands.Commands;
import net.minecraft.commands.arguments.item.ItemArgument;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.RegisterCommandsEvent;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.util.ObfuscationReflectionHelper;

/** Test servers only. "/sprint <ticks>" runs that many ticks without waiting between them, "/sprint 0" stops. */
@Mod("bossfight")
public class BossFight {
  static final Field NEXT = ObfuscationReflectionHelper.findField(MinecraftServer.class, "f_129726_");
  static boolean trace = System.getProperty("bossfight.trace") != null;
  int left;
  long ran, since;

  public BossFight() {
    MinecraftForge.EVENT_BUS.addListener(this::commands);
    MinecraftForge.EVENT_BUS.addListener(this::tick);
    MinecraftForge.EVENT_BUS.addListener((net.minecraftforge.event.entity.EntityLeaveLevelEvent e) -> {
      if (trace && e.getEntity() instanceof LivingEntity l && l.getMaxHealth() >= 40) new Exception("LEFT " + l + " " + l.getRemovalReason()).printStackTrace();
    });
  }

  void commands(RegisterCommandsEvent e) {
    e.getDispatcher().register(Commands.literal("sprint").requires(s -> s.hasPermission(2)).then(Commands.argument("ticks", IntegerArgumentType.integer(0)).executes(c -> {
      left = IntegerArgumentType.getInteger(c, "ticks");
      long ms = Util.getMillis() - since;
      String said = "ran " + ran + " ticks in " + ms + " ms";
      ran = 0;
      since = Util.getMillis();
      c.getSource().sendSuccess(() -> Component.literal(said), false);
      return 1;
    })));
    // "/wipe" removes everything but players at once: some bosses survive "/kill" or change into their next form
    e.getDispatcher().register(Commands.literal("wipe").requires(s -> s.hasPermission(2)).executes(c -> {
      int n = 0;
      for (ServerLevel l : c.getSource().getServer().getAllLevels()) {
        List<Entity> all = new ArrayList<>();
        l.getEntities().getAll().forEach(all::add);
        for (Entity x : all) if (!(x instanceof Player)) { x.discard(); n++; }
      }
      int k = n;
      c.getSource().sendSuccess(() -> Component.literal("removed " + k), false);
      return 1;
    }));
    // "/bossinfo" describes every living thing that is not a player, without the long lists
    e.getDispatcher().register(Commands.literal("bossinfo").requires(s -> s.hasPermission(2)).executes(c -> {
      StringBuilder b = new StringBuilder();
      for (Entity x : c.getSource().getServer().overworld().getEntities().getAll()) {
        if (!(x instanceof LivingEntity l) || x instanceof Player) continue;
        CompoundTag t = x.saveWithoutId(new CompoundTag());
        for (String k : "Attributes ForgeCaps ForgeData Brain ArmorItems HandItems UUID ArmorDropChances HandDropChances Motion Rotation Tags attributes".split(" ")) t.remove(k);
        String n = t.toString();
        b.append(x.getClass().getName()).append(" hp=").append(l.getHealth()).append(" safe=").append(x.isInvulnerable()).append(" noai=").append(l instanceof Mob m && m.isNoAi()).append(" target=").append(l instanceof Mob m2 && m2.getTarget() != null).append(' ').append(n, 0, Math.min(1500, n.length())).append('\n');
      }
      c.getSource().sendSuccess(() -> Component.literal(b.substring(0, Math.min(3500, b.length()))), false);
      return 1;
    }));
    // "/scaled <act> <item>" prints the item as a chest or boss of that act would give it
    e.getDispatcher().register(Commands.literal("scaled").requires(s -> s.hasPermission(2)).then(Commands.argument("act", IntegerArgumentType.integer(0)).then(Commands.argument("item", ItemArgument.item(e.getBuildContext())).executes(c -> {
      ItemStack i = ItemArgument.getItem(c, "item").createItemStack(1, false);
      try {
        Class.forName("net.dungeon_difficulty.logic.ItemScaling").getMethod("scale", ItemStack.class, int.class).invoke(null, i, IntegerArgumentType.getInteger(c, "act"));
      } catch (ReflectiveOperationException x) {
        throw new IllegalStateException(x);
      }
      c.getSource().sendSuccess(() -> Component.literal(BuiltInRegistries.ITEM.getKey(i.getItem()) + (i.getTag() == null ? "" : i.getTag().toString())), false);
      return 1;
    }))));
  }

  void tick(TickEvent.ServerTickEvent e) {
    if (e.phase != TickEvent.Phase.END) return;
    ran++;
    if (left <= 0) return;
    left--;
    try {
      NEXT.setLong(e.getServer(), Util.getMillis());
    } catch (IllegalAccessException x) {
      throw new IllegalStateException(x);
    }
  }
}

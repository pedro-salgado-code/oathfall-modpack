package fighttest;

import com.google.gson.*;
import com.mojang.brigadier.arguments.StringArgumentType;
import java.nio.file.*;
import java.util.*;
import net.minecraft.commands.Commands;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.*;
import net.minecraftforge.event.entity.living.*;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.fml.common.Mod;

/** Test only. Simulated players that wear real gear and fight by themselves. See README.md. */
@Mod("fighttest")
public class FightTest {
    static final Map<String, Fighter> FIGHTERS = new LinkedHashMap<>();
    static final Path OUT = Path.of("fight-test");

    public FightTest() {
        var bus = MinecraftForge.EVENT_BUS;
        bus.addListener(this::commands);
        bus.addListener((TickEvent.ServerTickEvent e) -> {
            if (e.phase == TickEvent.Phase.END) for (Fighter f : List.copyOf(FIGHTERS.values())) f.brainTick();
        });
        bus.addListener(EventPriority.LOWEST, (LivingHurtEvent e) -> {
            if (e.getEntity() instanceof Fighter f) f.raw = e.getAmount();
        });
        bus.addListener(EventPriority.LOWEST, (LivingDamageEvent e) -> {
            if (e.getEntity() instanceof Fighter f) f.onHit(e);
            if (e.getSource().getEntity() instanceof Fighter f && e.getEntity() != f) { f.onDealt(e.getEntity(), e.getAmount()); if (e.getAmount() > 300) System.out.println("BIG " + e.getAmount() + " " + e.getSource().getMsgId() + " by " + f.getScoreboardName() + " direct " + e.getSource().getDirectEntity()); }
        });
        bus.addListener(EventPriority.HIGHEST, (LivingDeathEvent e) -> {
            if (e.getEntity() instanceof Fighter f) { e.setCanceled(true); f.down("death"); }
            else { if (!FIGHTERS.isEmpty()) System.out.println("DEATH " + e.getEntity() + " by " + e.getSource().getMsgId() + " from " + e.getSource().getDirectEntity() + " / " + e.getSource().getEntity());
            for (Fighter f : FIGHTERS.values()) f.onDeath(e.getEntity()); }
        });
    }

    void commands(RegisterCommandsEvent ev) {
        ev.getDispatcher().register(Commands.literal("ft").requires(s -> s.hasPermission(2))
            .then(Commands.literal("start").then(Commands.argument("name", StringArgumentType.word())
                .then(Commands.argument("json", StringArgumentType.greedyString()).executes(c -> {
                    String name = StringArgumentType.getString(c, "name");
                    String msg;
                    try {
                        Files.createDirectories(OUT);
                        MinecraftServer server = c.getSource().getServer();
                        Fighter old = FIGHTERS.remove(name);
                        if (old != null) old.leave("restarted");
                        String arg = StringArgumentType.getString(c, "json");
                        JsonObject job = JsonParser.parseString(arg.startsWith("{") ? arg : Files.readString(Path.of(arg))).getAsJsonObject();
                        Fighter f = Fighter.join(server, name, job);
                        FIGHTERS.put(name, f);
                        msg = "started " + f.describe();
                    } catch (Exception x) { x.printStackTrace(); msg = "failed " + x; }
                    String m = msg; c.getSource().sendSuccess(() -> Component.literal(m), false); return 1;
                }))))
            .then(Commands.literal("stop").then(Commands.argument("name", StringArgumentType.word()).executes(c -> {
                Fighter f = FIGHTERS.remove(StringArgumentType.getString(c, "name"));
                if (f != null) f.leave("stopped");
                c.getSource().sendSuccess(() -> Component.literal(f == null ? "none" : f.summary().toString()), false); return 1;
            })))
            .then(Commands.literal("status").executes(c -> {
                StringBuilder b = new StringBuilder();
                for (Fighter f : FIGHTERS.values()) b.append(f.describe()).append('\n');
                c.getSource().sendSuccess(() -> Component.literal(b.isEmpty() ? "no fighters" : b.toString()), false); return 1;
            })));
    }
}

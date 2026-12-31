package dntest;

import com.google.gson.*;
import com.mojang.authlib.GameProfile;
import io.netty.channel.embedded.EmbeddedChannel;
import java.nio.file.*;
import java.util.*;
import net.blay09.mods.hardcorerevival.HardcoreRevival;
import net.minecraft.commands.Commands;
import net.minecraft.core.*;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.*;
import net.minecraft.network.protocol.*;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.*;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.ai.memory.MemoryModuleType;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.*;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.*;
import net.minecraftforge.event.entity.living.*;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.fml.common.Mod;

/** Test only, never ship. `dn run`: monsters from downed-test/jobs.json each fight a simulated player, who is then downed, and got up again. */
@Mod("dntest")
public class DnTest {
    static final Path DIR = Path.of("downed-test");
    static final int ENGAGE = 240, GRACE = 10, DOWN = 140, UP = 60, SIZE = 24, Y = 150;
    static final List<Lane> LANES = new ArrayList<>();
    static final Deque<String> JOBS = new ArrayDeque<>();
    static final JsonArray RESULTS = new JsonArray();

    public DnTest() {
        var bus = MinecraftForge.EVENT_BUS;
        bus.addListener((RegisterCommandsEvent e) -> e.getDispatcher().register(Commands.literal("dn").then(Commands.literal("list").executes(c -> {
            try { Files.createDirectories(DIR); Files.write(DIR.resolve("monsters.txt"), BuiltInRegistries.ENTITY_TYPE.stream().filter(t -> t.getCategory() == MobCategory.MONSTER).map(t -> EntityType.getKey(t).toString()).sorted().toList()); } catch (Exception x) { x.printStackTrace(); }
            return 1; })).then(Commands.literal("run").executes(c -> {
            try {
                JsonObject o = JsonParser.parseString(Files.readString(DIR.resolve("jobs.json"))).getAsJsonObject();
                Files.deleteIfExists(DIR.resolve("results.json"));
                while (!RESULTS.isEmpty()) RESULTS.remove(0);
                for (var j : o.getAsJsonArray("jobs")) JOBS.add(j.getAsString());
                for (int i = 0; i < o.get("lanes").getAsInt(); i++) LANES.add(new Lane(c.getSource().getServer(), i));
            } catch (Exception x) { x.printStackTrace(); }
            return 1;
        }))));
        bus.addListener((TickEvent.ServerTickEvent e) -> {
            if (e.phase != TickEvent.Phase.END || LANES.isEmpty()) return;
            LANES.removeIf(l -> !l.tick());
            if (LANES.isEmpty() || e.getServer().getTickCount() % 100 == 0) try { Files.writeString(DIR.resolve(LANES.isEmpty() ? "results.json" : "partial.json"), RESULTS.toString()); } catch (Exception x) { x.printStackTrace(); }
        });
        bus.addListener(EventPriority.HIGHEST, true, LivingAttackEvent.class, e -> count(e.getEntity(), e.getSource().getEntity(), "tried"));
        bus.addListener(EventPriority.HIGHEST, true, LivingHurtEvent.class, e -> count(e.getEntity(), e.getSource().getEntity(), "hit"));
    }

    static void count(LivingEntity to, Entity from, String what) {
        if (from == null || from instanceof Player) return;
        for (Lane l : LANES) if (to == l.a) l.add(what + "A"); else if (to == l.b) l.add(what + "B");
    }

    static class Dummy extends ServerPlayer {
        Dummy(MinecraftServer s, ServerLevel l, GameProfile p) { super(s, l, p); }
        static final Map<String, Dummy> KNOWN = new HashMap<>();
        static Dummy join(MinecraftServer s, String name) {
            if (KNOWN.containsKey(name)) return KNOWN.get(name);
            Dummy d = new Dummy(s, s.overworld(), new GameProfile(UUIDUtil.createOfflinePlayerUUID(name), name));
            Connection c = new Connection(PacketFlow.SERVERBOUND) { @Override public void send(Packet<?> p, PacketSendListener l) { } };
            new EmbeddedChannel(c);
            s.getPlayerList().placeNewPlayer(c, d);
            d.setGameMode(GameType.SURVIVAL);
            KNOWN.put(name, d);
            return d;
        }
        void put(double x, double z) { teleportTo(serverLevel(), x, Y, z, 0, 0); setDeltaMovement(Vec3.ZERO); }
        void live() { doTick(); serverLevel().getChunkSource().move(this); if (getY() < Y - 20) put(getX(), getZ()); }
        void full() { for (var f : List.copyOf(getActiveEffects())) removeEffect(f.getEffect()); setHealth(getMaxHealth()); getFoodData().setFoodLevel(20); }
    }

    static class Lane {
        final int x; final ServerLevel level; final Dummy a, b;
        String job; Mob mob; int t, phase; Vec3 fell; Map<String, Integer> n = new TreeMap<>(); JsonObject out;

        Lane(MinecraftServer s, int i) {
            x = i * 400; level = s.overworld();
            a = Dummy.join(s, "DownA" + i); b = Dummy.join(s, "FriendB" + i);
            a.put(x, 0); b.put(x, 300);
        }
        void add(String k) { n.merge(k, 1, Integer::sum); }
        AABB box() { return new AABB(x - 120, -64, -120, x + 120, 320, 120); }

        boolean tick() {
            a.live(); b.live();
            if (job == null) return next();
            t++;
            try { step(); } catch (Throwable x) { out.addProperty("error", x.toString()); x.printStackTrace(); done(); }
            return true;
        }
        boolean next() {
            job = JOBS.poll();
            if (job == null) return false;
            out = new JsonObject(); out.addProperty("job", job); t = 0; phase = 0; n.clear(); mob = null;
            for (Entity e : level.getEntitiesOfClass(Entity.class, box())) if (!(e instanceof Player)) e.discard();
            if (HardcoreRevival.getRevivalData(a).isKnockedOut()) HardcoreRevival.getManager().wakeup(a, false);
            for (BlockPos p : BlockPos.betweenClosed(x - SIZE, Y - 3, -SIZE, x + SIZE, Y + 12, SIZE))
                level.setBlock(p, p.getY() < Y ? Blocks.STONE.defaultBlockState() : Blocks.AIR.defaultBlockState(), 2);
            a.put(x + .5, .5); a.full(); b.full();
            if (job.endsWith("+")) b.put(x - 9.5, 9.5); else b.put(x + .5, 300.5);
            return true;
        }
        void phase(int p) { n.forEach((k, v) -> out.addProperty(phase + "." + k, v)); n.clear(); phase = p; t = 0; }
        void done() { phase(9); RESULTS.add(out); job = null; }
        boolean hunts(Mob m, Player p) {
            return m.getTarget() == p || m.getBrain().hasMemoryValue(MemoryModuleType.ATTACK_TARGET) && m.getBrain().getMemory(MemoryModuleType.ATTACK_TARGET).orElse(null) == p;
        }
        void look() {
            boolean ha = false, hb = false;
            for (Mob m : level.getEntitiesOfClass(Mob.class, box())) { ha |= hunts(m, a); hb |= hunts(m, b); }
            if (ha) { add("huntA"); out.addProperty(phase + ".lastHuntA", t); }
            if (hb) add("huntB");
        }
        void step() {
            if (b.getHealth() < b.getMaxHealth() || !b.isAlive()) b.setHealth(b.getMaxHealth());
            if (phase == 0) {
                a.setHealth(a.getMaxHealth());
                if (t == 5) {
                    var type = BuiltInRegistries.ENTITY_TYPE.get(new ResourceLocation(job.replace("+", "")));
                    Entity e = type.spawn(level, new BlockPos(x + 7, Y, 0), MobSpawnType.COMMAND);
                    if (!(e instanceof Mob m)) { out.addProperty("error", "not a mob: " + e); done(); return; }
                    mob = m; m.setPersistenceRequired();
                }
                if (mob == null) return;
                if (t == 25) mob.hurt(a.damageSources().playerAttack(a), 2);
                if (t == 45 && job.endsWith("+")) mob.hurt(b.damageSources().playerAttack(b), 1);
                if (t == 60 && !hunts(mob, a)) { mob.setTarget(a); add("forced"); }
                look();
                if (t > 60 && hunts(mob, a) && n.getOrDefault("hitA", 0) > 0 || t >= ENGAGE) {
                    phase(1);
                    a.full(); a.invulnerableTime = 0;
                    a.hurt(a.damageSources().mobAttack(mob), 1e6f);
                    a.invulnerableTime = 0;
                    if (!HardcoreRevival.getRevivalData(a).isKnockedOut()) { a.setHealth(1); a.invulnerableTime = 0; a.hurt(a.damageSources().generic(), 1e6f); a.invulnerableTime = 0; }
                    out.addProperty("down", HardcoreRevival.getRevivalData(a).isKnockedOut());
                    fell = a.position(); n.clear();
                }
            } else if (phase == 1) {
                if (t == GRACE) n.clear();
                if (t >= GRACE) look();
                double moved = a.position().multiply(1, 0, 1).distanceTo(fell.multiply(1, 0, 1));
                if (!out.has("moved") || out.get("moved").getAsDouble() < moved) out.addProperty("moved", Math.round(moved * 10) / 10.0);
                if (t >= DOWN) {
                    out.addProperty("stillDown", HardcoreRevival.getRevivalData(a).isKnockedOut());
                    out.addProperty("effects", a.getActiveEffects().stream().map(f -> f.getEffect().getDescriptionId()).toList().toString());
                    out.addProperty("mobAlive", mob.isAlive());
                    HardcoreRevival.getManager().wakeup(a, false); phase(2); a.full();
                }
            } else {
                a.setHealth(a.getMaxHealth()); look();
                if (t >= UP) done();
            }
        }
    }
}

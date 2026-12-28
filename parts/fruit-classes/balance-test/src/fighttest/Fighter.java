package fighttest;

import com.google.gson.*;
import com.mojang.authlib.GameProfile;
import io.netty.channel.embedded.EmbeddedChannel;
import java.nio.file.Files;
import java.util.*;
import java.util.function.Predicate;
import net.minecraft.commands.arguments.item.ItemParser;
import net.minecraft.core.BlockPos;
import net.minecraft.core.UUIDUtil;
import net.minecraft.core.registries.*;
import net.minecraft.network.*;
import net.minecraft.network.protocol.*;
import net.minecraft.resources.*;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.*;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.*;
import net.minecraft.world.item.*;
import net.minecraft.world.item.alchemy.*;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.pathfinder.*;
import net.minecraft.world.phys.*;
import net.minecraftforge.event.entity.living.LivingDamageEvent;

public class Fighter extends ServerPlayer {
    static final int SLOT_WEAPON = 0, SLOT_POTION = 1, SLOT_FOOD = 2;
    static final int GIVE_UP = 400, STUCK = 100;

    static class Tally { int hits; double total, max, maxRaw; }

    JsonObject job;
    Predicate<Entity> wanted;
    ItemStack weapon = ItemStack.EMPTY, potion = ItemStack.EMPTY;
    boolean dodge;
    int potions, food, potionsUsed, foodUsed;
    float drinkAt;

    int ticks, downs, teleports;
    float raw;
    double dealt, taken;
    boolean done;
    String ended = "running";
    LivingEntity target;
    int sinceDealt, sinceMoved, side = 1, combo;
    Vec3 lastPos = Vec3.ZERO;
    Path path;
    int pathAge;
    final Set<UUID> skipped = new HashSet<>();
    final Map<UUID, Integer> firstHit = new HashMap<>();
    final Map<String, Tally> takenBy = new TreeMap<>();
    final Map<String, List<Integer>> kills = new TreeMap<>();
    final List<String> skippedTypes = new ArrayList<>();
    final List<Integer> downTicks = new ArrayList<>();
    final StringBuilder log = new StringBuilder();

    FruitUser fruit;
    boolean swing = true, dummy, dummyFilled;

    Fighter(MinecraftServer s, ServerLevel l, GameProfile p) { super(s, l, p); }

    static Fighter join(MinecraftServer server, String name, JsonObject job) throws Exception {
        ServerLevel level = server.getLevel(ResourceKey.create(Registries.DIMENSION,
            new ResourceLocation(job.has("dim") ? job.get("dim").getAsString() : "minecraft:overworld")));
        Fighter f = new Fighter(server, level, new GameProfile(UUIDUtil.createOfflinePlayerUUID(name), name));
        f.job = job;
        Connection c = new Connection(PacketFlow.SERVERBOUND) {
            @Override public void send(Packet<?> p, PacketSendListener l) { }
        };
        new EmbeddedChannel(c);
        server.getPlayerList().placeNewPlayer(c, f);
        JsonArray pos = job.getAsJsonArray("pos");
        f.teleportTo(level, pos.get(0).getAsDouble(), pos.get(1).getAsDouble(), pos.get(2).getAsDouble(), 0, 0);
        f.setGameMode(GameType.SURVIVAL);
        f.getInventory().clearContent();
        f.removeAllEffects();
        f.equip();
        f.wanted = f.target(job.get("target"));
        f.dodge = job.has("mode") && job.get("mode").getAsString().equals("dodge");
        f.potions = job.has("potions") ? job.get("potions").getAsInt() : 0;
        f.food = job.has("food") ? job.get("food").getAsInt() : 0;
        f.drinkAt = job.has("drinkAt") ? job.get("drinkAt").getAsFloat() : 0.45f;
        f.foodData.setFoodLevel(20);
        f.foodData.setSaturation(8);
        f.setHealth(f.getMaxHealth());
        f.swing = !job.has("swing") || job.get("swing").getAsBoolean();
        f.dummy = job.has("dummy");
        if (job.has("fruit")) { f.fruit = new FruitUser(f, job); f.fruit.grant(); }
        return f;
    }

    static ItemStack parse(String s) throws Exception {
        var r = ItemParser.parseForItem(BuiltInRegistries.ITEM.asLookup(), new com.mojang.brigadier.StringReader(s));
        ItemStack i = new ItemStack(r.item());
        if (r.nbt() != null) i.setTag(r.nbt());
        return i;
    }

    void equip() throws Exception {
        for (var e : job.getAsJsonObject("gear").entrySet()) {
            EquipmentSlot s = EquipmentSlot.byName(e.getKey());
            ItemStack i = parse(e.getValue().getAsString());
            i.getOrCreateTag().putBoolean("Unbreakable", true);
            if (s == EquipmentSlot.MAINHAND) { weapon = i; getInventory().setItem(SLOT_WEAPON, i); } else setItemSlot(s, i);
        }
        potion = job.has("potion") ? parse(job.get("potion").getAsString())
            : PotionUtils.setPotion(new ItemStack(Items.POTION), Potions.STRONG_HEALING);
        getInventory().selected = SLOT_WEAPON;
        // applies the armor's attributes now, so that the health refill sees them
        super.tick(); doTick();
    }

    /** {"tag":t}, {"type":id} or {"box":[x1,z1,x2,z2]} for every hostile inside it. */
    Predicate<Entity> target(JsonElement e) {
        JsonObject o = e.getAsJsonObject();
        if (o.has("tag")) { String t = o.get("tag").getAsString(); return x -> x.getTags().contains(t); }
        if (o.has("type")) { String t = o.get("type").getAsString(); return x -> id(x).equals(t); }
        JsonArray b = o.getAsJsonArray("box");
        double x1 = b.get(0).getAsDouble(), z1 = b.get(1).getAsDouble(), x2 = b.get(2).getAsDouble(), z2 = b.get(3).getAsDouble();
        return x -> x instanceof Enemy && !(x instanceof Guardian) && x.getX() >= x1 && x.getX() <= x2 && x.getZ() >= z1 && x.getZ() <= z2;
    }

    static String id(Entity e) { return BuiltInRegistries.ENTITY_TYPE.getKey(e.getType()).toString(); }

    void brainTick() {
        if (done) return;
        ticks++; sinceDealt++; pathAge++;
        xxa = 0; zza = 0; setJumping(false); setSprinting(false);
        think();
        doTick();
        serverLevel().getChunkSource().move(this);
        if (job.has("maxTicks") && ticks >= job.get("maxTicks").getAsInt()) finish("time limit");
    }

    void think() {
        if (target == null || !target.isAlive() || target.isRemoved() || skipped.contains(target.getUUID()) || ticks % 20 == 0) choose();
        if (target == null) { if (ticks > 40 && !anyLeft()) finish("cleared"); return; }
        double reach = reach();
        double dist = gap(target);
        if (dummy) {
            // everything that hurts it counts, whoever the game says did it; it is healed at once
            // the first look only fills it up: the pack raises mobs' health by where they are
            if (dummyFilled) dealt += target.getMaxHealth() - target.getHealth();
            dummyFilled = true;
            target.setHealth(target.getMaxHealth());
            sinceDealt = 0;
        }
        if (fruit != null) {
            face(target);
            if (fruit.tick(dist < 8 && hasLineOfSight(target))) {
                // charging slows the player down to a crawl, but the weapon can still swing
                if (swing && dist <= reach && getAttackStrengthScale(0) >= 1f) swingAll(reach);
                return;
            }
        }
        boolean sees = hasLineOfSight(target);
        if (isUsingItem()) { retreat(target, 0.2f); return; }
        if (getInventory().selected != SLOT_WEAPON) { getInventory().selected = SLOT_WEAPON; attackStrengthTicker = 0; }
        if (potions != 0 && getHealth() < getMaxHealth() * drinkAt) { use(SLOT_POTION, potion.copy()); potions--; potionsUsed++; return; }
        if (food != 0 && foodData.needsFood() && foodData.getFoodLevel() <= 14 && (dist > 12 || !sees)) {
            use(SLOT_FOOD, new ItemStack(Items.COOKED_BEEF)); food--; foodUsed++; return;
        }
        face(target);
        boolean ready = getAttackStrengthScale(0) >= 1f;
        if (dist <= reach && sees) {
            sinceMoved = 0; path = null;
            if (ready && swing) swingAll(reach);
            else if (dodge) retreat(target, 1f);
        } else if (sees && dist < reach + 3 && Math.abs(target.getY() - getY()) < 1.5) {
            if (dodge && !ready) retreat(target, 1f); else { zza = 1; setSprinting(true); if (horizontalCollision) setJumping(true); }
            unstick();
        } else { walk(); unstick(); }
        if (sinceDealt > (job.has("giveUp") ? job.get("giveUp").getAsInt() : GIVE_UP)) {
            skipped.add(target.getUUID()); skippedTypes.add(id(target)); target = null; sinceDealt = 0;
        }
    }

    /** A boss in its opening scene can't be hurt yet, so the fighter waits for it instead of ending the fight. */
    boolean anyLeft() {
        if (!job.has("wait")) return false;
        for (Entity e : serverLevel().getEntities().getAll()) if (e instanceof LivingEntity l && l.isAlive() && wanted.test(e) && !skipped.contains(e.getUUID())) return true;
        return false;
    }

    double gap(Entity e) { return Math.sqrt(e.getBoundingBox().distanceToSqr(getEyePosition())); }

    void choose() {
        LivingEntity best = null; double bd = 1e9;
        for (Entity e : serverLevel().getEntities().getAll()) {
            if (!(e instanceof LivingEntity l) || e instanceof net.minecraft.world.entity.player.Player || !l.isAlive()
                || (l.isInvulnerable() && !job.has("wait")) || skipped.contains(l.getUUID()) || !wanted.test(e)) continue;
            double d = distanceTo(l) + (hasLineOfSight(l) ? 0 : 12) + Math.abs(l.getY() - getY()) * 2 - (l == target ? 3 : 0);
            if (d < bd) { bd = d; best = l; }
        }
        if (best != target) { target = best; path = null; sinceDealt = 0; sinceMoved = 0; }
    }

    void use(int slot, ItemStack i) {
        getInventory().setItem(slot, i); getInventory().selected = slot; startUsingItem(InteractionHand.MAIN_HAND);
    }

    void face(Entity e) {
        face(e.getX(), e.getZ());
        double dy = e.getBoundingBox().getCenter().y - getEyeY(), flat = Math.hypot(e.getX() - getX(), e.getZ() - getZ());
        setXRot((float) -Math.toDegrees(Math.atan2(dy, Math.max(flat, 0.1))));
    }
    void face(double x, double z) {
        float y = (float) Math.toDegrees(Math.atan2(z - getZ(), x - getX())) - 90;
        setYRot(y); setYHeadRot(y);
    }

    void retreat(Entity e, float speed) {
        face(e);
        if (horizontalCollision || ticks % 60 == 0) side = -side;
        zza = -0.8f * speed; xxa = 0.6f * side * speed;
    }

    void walk() {
        if (path == null || path.isDone() || pathAge > 20) {
            Zombie z = new Zombie(serverLevel());
            z.setPos(position()); z.setOnGround(true);
            z.getAttribute(Attributes.FOLLOW_RANGE).setBaseValue(96);
            var nav = new net.minecraft.world.entity.ai.navigation.GroundPathNavigation(z, serverLevel());
            nav.setCanOpenDoors(true); nav.setMaxVisitedNodesMultiplier(8);
            path = nav.createPath(target.blockPosition(), 1);
            pathAge = 0;
            if (path != null && path.getNodeCount() > 1) path.advance();
        }
        if (path == null || path.isDone()) { zza = 1; return; }
        Node n = path.getNextNode();
        double dx = n.x + 0.5 - getX(), dz = n.z + 0.5 - getZ();
        if (dx * dx + dz * dz < 0.25 && Math.abs(n.y - getY()) < 1.2) {
            path.advance();
            if (path.isDone()) return;
            n = path.getNextNode();
        }
        face(n.x + 0.5, n.z + 0.5);
        zza = 1; setSprinting(true);
        if (n.y > getY() + 0.6 || horizontalCollision || isInWater()) setJumping(true);
        var door = serverLevel().getBlockState(new BlockPos(n.x, n.y, n.z));
        if (door.getBlock() instanceof net.minecraft.world.level.block.DoorBlock d && d.type().canOpenByHand())
            d.setOpen(this, serverLevel(), door, new BlockPos(n.x, n.y, n.z), true);
    }

    /** Puzzles, gaps and locked doors are not part of the fight, so a stuck fighter is put beside its target. */
    void unstick() {
        if (position().distanceTo(lastPos) > 1.5) { lastPos = position(); sinceMoved = 0; return; }
        if (++sinceMoved < STUCK) return;
        sinceMoved = 0;
        BlockPos t = target.blockPosition(), best = null; double bs = -1;
        for (BlockPos p : BlockPos.betweenClosed(t.offset(-7, -3, -7), t.offset(7, 2, 7))) {
            if (!serverLevel().getBlockState(p.below()).isCollisionShapeFullBlock(serverLevel(), p.below())) continue;
            if (!serverLevel().noCollision(this, getType().getDimensions().makeBoundingBox(Vec3.atBottomCenterOf(p)))) continue;
            Vec3 eye = Vec3.atBottomCenterOf(p).add(0, 1.62, 0);
            if (serverLevel().clip(new net.minecraft.world.level.ClipContext(eye, target.getEyePosition(),
                net.minecraft.world.level.ClipContext.Block.COLLIDER, net.minecraft.world.level.ClipContext.Fluid.NONE, this)).getType() != HitResult.Type.MISS) continue;
            double d = p.distSqr(t);
            if (d > bs) { bs = d; best = p.immutable(); }
        }
        if (best == null) { skipped.add(target.getUUID()); skippedTypes.add(id(target)); target = null; return; }
        teleports++;
        teleportTo(best.getX() + 0.5, best.getY(), best.getZ() + 0.5);
        path = null;
    }

    // Better Combat: reach, swing angle and combo multipliers of the weapon, hitting everything in the arc
    Object bc() {
        try { return Class.forName("net.bettercombat.logic.WeaponRegistry").getMethod("getAttributes", ItemStack.class).invoke(null, weapon); }
        catch (Exception e) { return null; }
    }
    double reachCache = -1;
    double reach() {
        if (reachCache < 0) try {
            Object a = bc(); reachCache = a == null ? 3 : (double) a.getClass().getMethod("attackRange").invoke(a);
        } catch (Exception e) { reachCache = 3; }
        return reachCache;
    }

    void swingAll(double reach) {
        double angle = 90, mult = 1;
        try {
            Object a = bc();
            Object[] all = (Object[]) a.getClass().getMethod("attacks").invoke(a);
            Object at = all[combo++ % all.length];
            angle = (double) at.getClass().getMethod("angle").invoke(at);
            mult = (double) at.getClass().getMethod("damageMultiplier").invoke(at);
        } catch (Exception e) { }
        UUID m = UUID.fromString("5d0c8f7e-54b0-4e43-9d9c-0d8f4a1f0001");
        var dmg = getAttribute(Attributes.ATTACK_DAMAGE);
        dmg.removeModifier(m);
        dmg.addTransientModifier(new net.minecraft.world.entity.ai.attributes.AttributeModifier(m, "combo", mult - 1,
            net.minecraft.world.entity.ai.attributes.AttributeModifier.Operation.MULTIPLY_TOTAL));
        int full = attackStrengthTicker;
        Vec3 look = Vec3.directionFromRotation(0, getYRot());
        for (Entity e : serverLevel().getEntities(this, getBoundingBox().inflate(reach + 1))) {
            if (!(e instanceof LivingEntity l) || !l.isAlive() || e instanceof net.minecraft.world.entity.player.Player) continue;
            if (l != target && (!wanted.test(l) || gap(l) > reach || !hasLineOfSight(l))) continue;
            Vec3 to = l.position().subtract(position()).multiply(1, 0, 1).normalize();
            if (l != target && Math.toDegrees(Math.acos(Math.min(1, to.dot(look)))) > Math.max(angle, 40) / 2) continue;
            attackStrengthTicker = full; l.invulnerableTime = 0;
            attack(l);
        }
        attackStrengthTicker = 0;
        swing(InteractionHand.MAIN_HAND);
        dmg.removeModifier(m);
    }

    void onHit(LivingDamageEvent e) {
        var s = e.getSource();
        String who = s.getEntity() == null ? "world:" + s.getMsgId() : id(s.getEntity());
        Tally t = takenBy.computeIfAbsent(who, k -> new Tally());
        t.hits++; t.total += e.getAmount(); t.max = Math.max(t.max, e.getAmount()); t.maxRaw = Math.max(t.maxRaw, raw);
        taken += e.getAmount();
        boolean fatal = e.getAmount() >= getHealth();
        log.append(String.format(Locale.ROOT, "{\"t\":%d,\"from\":\"%s\",\"type\":\"%s\",\"raw\":%.2f,\"final\":%.2f,\"health\":%.1f,\"down\":%b}\n",
            ticks, who, s.getMsgId(), raw, e.getAmount(), getHealth(), fatal));
        if (fatal) { e.setAmount(0); down(who); }
    }

    void down(String who) {
        downs++; downTicks.add(ticks); setHealth(getMaxHealth()); clearFire(); removeAllEffects(); invulnerableTime = 40;
    }

    void onDealt(LivingEntity e, float amount) {
        if (!dummy) dealt += Math.min(amount, e.getHealth()); sinceDealt = 0; firstHit.putIfAbsent(e.getUUID(), ticks);
    }

    void onDeath(LivingEntity e) {
        Integer t = firstHit.remove(e.getUUID());
        if (t != null) kills.computeIfAbsent(id(e), k -> new ArrayList<>()).add(ticks - t);
    }

    String describe() {
        return String.format(Locale.ROOT, "%s %s t=%d hp=%.0f/%.0f armor=%.0f tough=%.0f atk=%.1f spd=%.2f reach=%.1f pos=%.0f,%.0f,%.0f target=%s kills=%d downs=%d potions=%d taken=%.0f tp=%d",
            getGameProfile().getName(), ended, ticks, getHealth(), getMaxHealth(), getAttributeValue(Attributes.ARMOR), getAttributeValue(Attributes.ARMOR_TOUGHNESS),
            getAttributeValue(Attributes.ATTACK_DAMAGE), getAttributeValue(Attributes.ATTACK_SPEED), reach(), getX(), getY(), getZ(),
            target == null ? "-" : id(target) + "@" + target.blockPosition().toShortString() + " " + Math.round(target.getHealth()),
            kills.values().stream().mapToInt(List::size).sum(), downs, potionsUsed, taken, teleports);
    }

    JsonObject summary() {
        Gson g = new Gson(); JsonObject o = new JsonObject();
        o.addProperty("name", getGameProfile().getName()); o.addProperty("ended", ended); o.addProperty("seconds", ticks / 20.0);
        o.addProperty("maxHealth", getMaxHealth()); o.addProperty("downs", downs); o.addProperty("potions", potionsUsed); o.addProperty("food", foodUsed);
        o.addProperty("taken", taken); o.addProperty("dealt", dealt); o.addProperty("teleports", teleports);
        if (fruit != null) { o.addProperty("casts", fruit.casts); o.addProperty("spends", fruit.spends); o.addProperty("chargeSeconds", fruit.chargeTicks / 20.0); o.add("used", g.toJsonTree(fruit.used)); }
        o.add("downAt", g.toJsonTree(downTicks)); o.add("takenBy", g.toJsonTree(takenBy)); o.add("killTicks", g.toJsonTree(kills)); o.add("skipped", g.toJsonTree(skippedTypes));
        return o;
    }

    /** Writes the result; the fighter stays in the world, idle, until "ft stop". */
    void finish(String why) {
        if (done) return;
        done = true; ended = why;
        try {
            Files.writeString(FightTest.OUT.resolve(getGameProfile().getName() + ".json"), summary().toString());
            Files.writeString(FightTest.OUT.resolve(getGameProfile().getName() + ".hits.jsonl"), log.toString());
        } catch (Exception x) { x.printStackTrace(); }
    }

    void leave(String why) {
        finish(why);
        if (fruit != null) fruit.release();
        server.getPlayerList().remove(this);
    }
}

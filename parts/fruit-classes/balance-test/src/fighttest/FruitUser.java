package fighttest;

import com.google.gson.JsonObject;
import net.minecraft.server.MinecraftServer;
import spmovesets.spmovesets.events.activar_fruta.FruitStateHelper;
import spmovesets.spmovesets.movesets.ActivateAbilityPacket;
import spmovesets.spmovesets.movesets.ActivateAbilityPacket.Ability;
import spmovesets.spmovesets.movesets.ChanneledAbilityPacket;
import spmovesets.spmovesets.movesets.ChanneledAbilityPacket.ChanneledAbility;
import spmovesets.spmovesets.movesets.Elementos.Ope.Ab1.RoomEntity;
import spmovesets.spmovesets.movesets.energy.EnergyManager;

/**
 * Uses a fruit's moves like a simple player would: the earned moves in turn, the key held for a moment (which is what
 * the hold moves need), and energy charged when it runs low. The mod itself enforces cooldowns, energy and cast locks.
 */
class FruitUser {
    static final int EVERY = 12, HOLD = 25;
    final Fighter f;
    final String fruit;
    final int moves;
    final int awaken;
    int next, holding, holdTicks, wait;
    boolean charging;
    float best;
    int stale;
    int casts, spends, chargeTicks;
    final int only;
    float last = -1;
    final int[] used = new int[8];

    FruitUser(Fighter f, JsonObject job) {
        this.f = f;
        fruit = job.get("fruit").getAsString();
        moves = job.get("moves").getAsInt();
        awaken = job.has("awaken") ? job.get("awaken").getAsInt() : 0;
        only = job.has("only") ? job.get("only").getAsInt() : 0;
    }

    private void console(String command) {
        MinecraftServer s = f.server;
        s.getCommands().performPrefixedCommand(s.createCommandSourceStack().withSuppressedOutput(), command);
    }

    /** The same advancements that oathfall_fruits.js grants. The scripts must know the fruit too, for its awakenings. */
    void grant() {
        String who = f.getGameProfile().getName();
        console("execute as " + who + " run fruit choose " + fruit);
        console("execute as " + who + " run fruit moves " + moves);
        console("execute as " + who + " run fruit awaken " + awaken);
        console("advancement grant " + who + " only spmovesets:" + fruit);
        for (int i = 1; i <= moves; i++) console("advancement grant " + who + " only spmovesets:" + fruit + "_ab" + i);
        for (int i = 1; i <= (moves >= 5 ? 4 : 3); i++) console("advancement grant " + who + " only spmovesets:energylvl" + i);
        EnergyManager.addEnergy(f, 100);
    }

    private boolean roomOpen() {
        return !f.serverLevel().getEntitiesOfClass(RoomEntity.class, f.getBoundingBox().inflate(48)).isEmpty();
    }

    /** True while the fighter stands to charge, so it neither walks nor swings. */
    boolean tick(boolean close) {
        if (f.tickCount < 10) return false;
        if (!FruitStateHelper.isFruitActive(f)) {
            if (f.tickCount % 40 == 10) ActivateAbilityPacket.apply(f, Ability.ACTIVAR_DESACTIVAR_FRUTA);
            return false;
        }
        if (holding != 0) {
            if (++holdTicks < HOLD) return false;
            ChanneledAbilityPacket.apply(f, ChanneledAbility.values()[holding - 1], false);
            holding = 0;
        }
        float energy = EnergyManager.getEnergy(f.getUUID());
        // a move that went off paid energy, also when the mod started it a moment after the key
        if (last >= 0 && energy < last - 5) spends++;
        last = energy;
        if (!charging && energy < 50) { charging = true; best = energy; stale = 0; EnergyManager.startCharging(f); }
        if (System.getProperty("fruit.trace") != null || java.nio.file.Files.exists(java.nio.file.Path.of("fruit-trace"))) if (f.tickCount % 20 == 0)
            System.out.println("TRACE " + fruit + " t=" + f.tickCount + " energy=" + energy + " level=" + EnergyManager.getEnergyLevel(f) + " charging=" + charging + " casts=" + casts);
        if (charging) {
            chargeTicks++;
            // the mod drops the charge when a move still runs or something hits; a player would hold the key again
            if (energy > best) { best = energy; stale = 0; }
            else if (++stale % 20 == 0) { EnergyManager.stopCharging(f); EnergyManager.startCharging(f); }
            if (energy < 100 && stale < 100) return true;
            charging = false;
            EnergyManager.stopCharging(f);
        }
        if (--wait > 0 || !close) return false;
        wait = EVERY;
        int move = only != 0 ? only : next++ % moves + 1;
        // flying moves carry the simulated player out of reach of what it fights, which a person would not let happen
        if (only == 0 && (fruit.equals("atsu") && move == 4 || fruit.equals("goddy") && move == 5)) return false;
        // Ope's first move opens the sphere the others need, and pressed again would close it
        if (fruit.equals("ope")) {
            if (!roomOpen()) move = 1;
            else if (move == 1) return false;
            else if (only == 1) return false;
        }
        ActivateAbilityPacket.apply(f, Ability.values()[move]);
        ChanneledAbilityPacket.apply(f, ChanneledAbility.values()[move - 1], true);
        holding = move;
        holdTicks = 0;
        casts++;
        used[move]++;
        return false;
    }

    void release() {
        if (charging) EnergyManager.stopCharging(f);
    }
}

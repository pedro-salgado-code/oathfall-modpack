package racetest;

import com.google.gson.*;
import com.mojang.authlib.GameProfile;
import java.nio.file.*;
import java.util.*;
import net.elementary.races.*;
import net.elementary.races.subraces.*;
import net.elementary.races.talents.*;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.*;
import net.minecraft.resources.*;
import net.minecraft.server.level.*;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Zombie;
import net.minecraft.world.level.block.Blocks;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.common.util.FakePlayer;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.fml.common.Mod;

/** Casts every racial power with a stand-in player next to a zombie and writes down what happened. Test servers only. */
@Mod("racetest")
public class RaceTest {
  record Case(String race, String power, String sub) {}
  final Deque<Case> todo = new ArrayDeque<>();
  final JsonObject out = new JsonObject();
  int tick = 0, wait = 0, n = 0; Case now; FakePlayer p, ally; Zombie z; JsonObject r; float hp;

  public RaceTest() { MinecraftForge.EVENT_BUS.addListener(this::onTick); }

  void onTick(TickEvent.ServerTickEvent e) {
    if (e.phase != TickEvent.Phase.END || !Files.exists(Path.of("racetest"))) return;
    ServerLevel l = e.getServer().m_129783_();
    if (tick++ == 0) {
      for (RaceDefinition d : RaceCatalog.defaults().races()) {
        todo.add(new Case(d.id(), "", ""));
        TalentService.tree(d.id()).talents().stream().filter(TalentDefinition::isFinal).forEach(t -> todo.add(new Case(d.id(), t.id(), "")));
        SubraceTalents.forRace(d.id()).forEach(s -> todo.add(new Case(d.id(), "", s.id())));
      }
      for (int x = -8; x < 9; x++) for (int q = -8; q < 9; q++) l.m_46597_(at(l).m_7918_(x, -1, q), Blocks.f_50069_.m_49966_());
      return;
    }
    if (tick < 40) return;
    try { step(l); } catch (Throwable t) { t.printStackTrace(); if (r != null) r.addProperty("error", t.toString()); wait = 0; close(); }
  }

  BlockPos at(ServerLevel l) { BlockPos s = l.m_220360_(); return new BlockPos(s.m_123341_(), 250, s.m_123343_()); }

  void step(ServerLevel l) throws Exception {
    if (now == null) {
      if (todo.isEmpty()) {
        if (!out.has("done")) { types(l); out.addProperty("done", true);
          Files.writeString(Path.of("racetest-answer.json"), new GsonBuilder().setPrettyPrinting().create().toJson(out)); }
        return;
      }
      now = todo.poll(); r = new JsonObject(); begin(l); return;
    }
    wait++;
    if (now.race.equals("human") && now.sub.isEmpty()) { RaceAbilities.tickRecovery(p); if (wait < 165) return; }
    boolean charge = now.power.equals("savage_charge") || now.power.equals("abyssal_charge");
    if (wait == 1) {
      if (charge) { p.m_6034_(z.m_20185_(), p.m_20186_() + 0.3, z.m_20189_() - 0.6); p.m_6853_(false); }
      return;
    }
    if (wait < 4) return;
    r.addProperty("lost", hp - z.m_21223_());
    r.add("target", effects(z)); 
    if (now.race.equals("human") && now.sub.isEmpty()) { r.addProperty("healed", p.m_21223_() - 4); r.addProperty("allyHealed", ally.m_21223_() - 4); }
    close();
  }

  void close() {
    if (now == null) return;
    out.add(now.race + "/" + now.power + now.sub, r);
    z.m_146870_(); 
    try { ally.m_9236_().m_7654_().m_129892_(); ((ServerLevel) ally.m_9236_()).m_143261_(ally, Entity.RemovalReason.DISCARDED); } catch (Throwable t) { r.addProperty("remove", t.toString()); }
    now = null; wait = 0;
  }

  FakePlayer player(ServerLevel l, double dx, double dz) {
    n++;
    FakePlayer q = new FakePlayer(l, new GameProfile(new UUID(77, n), "t" + n));
    BlockPos b = at(l);
    q.m_7678_(b.m_123341_() + 0.5 + dx, b.m_123342_(), b.m_123343_() + 0.5 + dz, 0f, 0f);
    q.m_6853_(true);
    q.m_21051_(Attributes.f_22281_).m_22100_(7);
    return q;
  }

  Zombie zombie(ServerLevel l) {
    Zombie q = new Zombie(l); BlockPos b = at(l);
    q.m_7678_(b.m_123341_() + 0.5, b.m_123342_(), b.m_123343_() + 2.5, 180f, 0f);
    q.m_21557_(true); q.m_21530_();
    l.m_7967_(q);
    q.m_21051_(Attributes.f_22276_).m_22100_(1000); q.m_21051_(Attributes.f_22284_).m_22100_(0); q.m_21153_(1000);
    return q;
  }

  void begin(ServerLevel l) {
    p = player(l, 0, 0); ally = player(l, -3, 0); z = zombie(l);
    l.m_8834_(ally);
    var board = l.m_6188_(); var team = board.m_83489_("rt"); if (team == null) team = board.m_83492_("rt");
    board.m_6546_(p.m_6302_(), team); board.m_6546_(ally.m_6302_(), team);
    RaceData.set(p, ElementaryRaces.RACE, now.race); RaceData.set(p, ElementaryRaces.SELECTED, true);
    TalentTree tree = TalentService.tree(now.race);
    Map<String, Integer> ranks = new HashMap<>();
    String fin = now.power;
    if (!now.sub.isEmpty()) fin = tree.talents().stream().filter(TalentDefinition::isFinal).findFirst().get().id();
    if (!fin.isEmpty()) {
      String f = fin;
      String branch = tree.find(f).get().branch(); int k = 0;
      for (TalentDefinition t : tree.talents()) if (t.branch().equals(branch) && !t.isFinal()) ranks.put(t.id(), k++ < 2 ? 3 : 1);
      ranks.put(f, 1);
    }
    RaceData.set(p, ElementaryRaces.TALENTS, new TalentState(20, now.race, ranks, 1, Map.of()));
    TalentService.refresh(p);
    if (!now.sub.isEmpty()) {
      SubraceService.adminSet(p, now.sub);
      SubraceTalents.Definition s = SubraceTalents.find(now.sub).get();
      ranks.put(s.root().id(), 1); ranks.put(s.talents().get(1).id(), 1); ranks.put(s.talents().get(2).id(), 1); ranks.put(s.talents().get(3).id(), 1); ranks.put(s.ultimate().id(), 1);
      ranks.entrySet().removeIf(x -> x.getValue() == 0);
      RaceData.set(p, ElementaryRaces.TALENTS, new TalentState(20, now.race, ranks, 2, Map.of()));
      TalentService.refresh(p);
    }
    p.m_21153_(4); ally.m_21153_(4); hp = z.m_21223_(); 
    if (now.sub.isEmpty()) {
      TalentSpell s = TalentService.spell(p);
      r.addProperty("spell", s.id()); r.addProperty("cooldown", s.cooldown()); r.addProperty("active", s.activeSeconds());
      r.add("values", new Gson().toJsonTree(s.values()));
      r.addProperty("cast", RaceAbilities.activate(p));
    } else {
      long t = l.m_7654_().m_129783_().m_46467_();
      r.addProperty("cast", SubraceAbilities.activate(p));
      r.addProperty("cooldown", (RelicProgress.get(p.f_8924_).player(p.m_20148_()).subraceReadyAt() - t) / 20.0);
    }
    r.add("self", effects(p)); r.add("ally", effects(ally));
    r.addProperty("speed", Math.round(p.m_20184_().m_82553_() * 100) / 100.0);
    r.addProperty("up", Math.round(p.m_20184_().f_82480_ * 100) / 100.0);
  }

  JsonObject effects(LivingEntity x) {
    JsonObject o = new JsonObject();
    for (MobEffectInstance m : x.m_21220_()) o.addProperty(BuiltInRegistries.f_256974_.m_7981_(m.m_19544_()).m_135815_(), (m.m_19564_() + 1) + " x " + m.m_19557_() / 20.0 + "s");
    return o;
  }

  void types(ServerLevel l) {
    JsonObject o = new JsonObject();
    for (String id : List.of("giant_stomp","dwarf_shockwave","faun_charge","triton_abyssal_impact","giant_thunder","lupine_hunting_leap","triton_abyss_call","runic_strike","fire","fire_block")) {
      z = zombie(l); p = player(l, 0, 0); hp = z.m_21223_();
      DamageSource s = id.startsWith("fire") ? (id.equals("fire") ? TieflingAbilities.flameSource(p) : p.m_269291_().m_269387_())
        : new DamageSource(l.m_9598_().m_175515_(Registries.f_268580_).m_246971_(ResourceKey.m_135785_(Registries.f_268580_, new ResourceLocation("elementary_races", id))), p);
      z.m_6469_(s, 4); o.addProperty(id, hp - z.m_21223_()); z.m_146870_();
    }
    out.add("types", o);
  }
}

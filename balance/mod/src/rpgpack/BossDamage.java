package rpgpack;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashMap;
import java.util.Map;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Player;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.entity.living.LivingDamageEvent;
import net.minecraftforge.event.entity.living.LivingEvent;
import net.minecraftforge.event.entity.living.LivingHurtEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.loading.FMLPaths;

/**
 * Scales, then caps, the raw damage (before armor) that a listed boss deals to a player.
 * The caps run after other mods, because some raise the damage late: Cataclysm's Wetness doubles
 * Scylla's lightning and The Immortal adds half to some hits.
 */
@Mod("rpgpack_balance")
public class BossDamage {
  /** After armor, one boss hit never takes more than this share of the player's full health. */
  static final float MAX_SHARE = 0.8f;

  record Rule(float scale, float max) {}

  private final Map<String, Rule> rules = new HashMap<>();

  public BossDamage() throws IOException {
    Path file = FMLPaths.CONFIGDIR.get().resolve("rpgpack/boss_damage.json");
    if (!Files.exists(file)) return;
    JsonObject json = JsonParser.parseString(Files.readString(file)).getAsJsonObject();
    json.entrySet().forEach(e -> {
      JsonObject r = e.getValue().getAsJsonObject();
      rules.put(e.getKey(), new Rule(r.get("scale").getAsFloat(), r.get("max").getAsFloat()));
    });
    MinecraftForge.EVENT_BUS.addListener(EventPriority.HIGH, this::scale);
    MinecraftForge.EVENT_BUS.addListener(EventPriority.LOW, this::capRaw);
    MinecraftForge.EVENT_BUS.addListener(EventPriority.LOW, this::capFinal);
  }

  private Rule rule(LivingEvent event, DamageSource source) {
    Entity attacker = source.m_7639_();
    if (attacker == null || !(event.getEntity() instanceof Player)) return null;
    return rules.get(BuiltInRegistries.f_256780_.m_7981_(attacker.m_6095_()).toString());
  }

  private void scale(LivingHurtEvent event) {
    Rule rule = rule(event, event.getSource());
    if (rule != null) event.setAmount(Math.min(event.getAmount() * rule.scale(), rule.max()));
  }

  private void capRaw(LivingHurtEvent event) {
    Rule rule = rule(event, event.getSource());
    if (rule != null) event.setAmount(Math.min(event.getAmount(), rule.max()));
  }

  private void capFinal(LivingDamageEvent event) {
    if (rule(event, event.getSource()) != null) event.setAmount(Math.min(event.getAmount(), event.getEntity().m_21233_() * MAX_SHARE));
  }
}

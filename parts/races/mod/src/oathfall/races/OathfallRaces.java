package oathfall.races;

import java.util.List;
import java.util.Objects;
import java.util.Set;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageType;
import net.minecraft.world.damagesource.DamageTypes;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.player.Player;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.entity.living.LivingHurtEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.fml.common.Mod;

/** Racial powers that deal damage grow with the player's gear, so they still matter in the later acts. */
@Mod("oathfall_races")
public class OathfallRaces {
  private static final double GEAR_SHARE = 0.5;
  /** runic_strike is left out: it is a small bonus on every melee hit, which already carries the weapon. */
  private static final Set<String> POWERS = Set.of(
      "giant_stomp", "dwarf_shockwave", "faun_charge", "triton_abyssal_impact", "giant_thunder", "lupine_hunting_leap", "triton_abyss_call");
  private static final List<ResourceLocation> GEAR = List.of(
      new ResourceLocation("generic.attack_damage"),
      new ResourceLocation("ranged_weapon", "damage"),
      new ResourceLocation("spell_power", "arcane"),
      new ResourceLocation("spell_power", "fire"),
      new ResourceLocation("spell_power", "frost"),
      new ResourceLocation("spell_power", "healing"),
      new ResourceLocation("spell_power", "lightning"),
      new ResourceLocation("spell_power", "soul"),
      new ResourceLocation("spell_power", "air"),
      new ResourceLocation("spell_power", "water"),
      new ResourceLocation("spell_power", "earth"));

  public OathfallRaces() {
    MinecraftForge.EVENT_BUS.addListener(EventPriority.HIGH, OathfallRaces::onHurt);
  }

  private static void onHurt(LivingHurtEvent event) {
    DamageSource source = event.getSource();
    if (source.m_7639_() instanceof Player player && isPower(source, player)) {
      event.setAmount(event.getAmount() + (float) (GEAR_SHARE * bestGearDamage(player)));
    }
  }

  private static boolean isPower(DamageSource source, Player player) {
    // The tiefling powers use the plain fire type, but with the player as the attacker.
    if (source.m_276093_(DamageTypes.f_268631_)) return source.m_7640_() == player;
    return source.m_269150_().m_203543_()
        .map(ResourceKey::m_135782_)
        .filter(id -> id.m_135827_().equals("elementary_races") && POWERS.contains(id.m_135815_()))
        .isPresent();
  }

  /** Highest of melee damage, bow damage and spell power, so every class gets the same out of it. */
  public static double bestGearDamage(Player player) {
    return GEAR.stream()
        .map(BuiltInRegistries.f_256951_::m_7745_)
        .filter(Objects::nonNull)
        .filter(a -> player.m_21204_().m_22171_(a))
        .mapToDouble(player::m_21133_)
        .max().orElse(0);
  }
}

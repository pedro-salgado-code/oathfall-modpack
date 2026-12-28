package oathfall.enchants;

import net.minecraftforge.common.ForgeConfigSpec;
import net.minecraftforge.common.ForgeConfigSpec.DoubleValue;
import net.minecraftforge.common.ForgeConfigSpec.IntValue;

/** config/oathfall_enchants-common.toml. Shares are parts of the hit that caused the effect, before armor. Times are in ticks, 20 a second. */
final class Numbers {
  private static final ForgeConfigSpec.Builder B = new ForgeConfigSpec.Builder();

  static final DoubleValue BIG_HEALTH = number("general.big_enemy_health", "An enemy with this much health can't be frozen, pulled or pushed, and Lifesteal is slower on it", 150, 1, 100000);

  static final DoubleValue CHAIN_FIRST = share("chain_lightning.first_jump", 0.4);
  static final DoubleValue CHAIN_LOSS = share("chain_lightning.less_per_jump", 0.1);
  static final IntValue CHAIN_JUMPS = ticks("chain_lightning.jumps", 3);
  static final IntValue CHAIN_WAIT = ticks("chain_lightning.wait", 30);

  static final IntValue FROST_HITS = ticks("frostbite.hits_to_freeze", 4);
  static final IntValue FROST_TIME = ticks("frostbite.frozen_time", 30);
  static final IntValue FROST_WAIT = ticks("frostbite.wait_per_enemy", 160);
  static final DoubleValue FROST_SHATTER = share("frostbite.shatter", 0.5);
  static final DoubleValue FROST_BIG_BONUS = share("frostbite.bonus_on_big_enemies", 0.15);

  static final DoubleValue RHYTHM_STEP = share("battle_rhythm.speed_per_step", 0.03);
  static final IntValue RHYTHM_STEPS = ticks("battle_rhythm.most_steps", 5);
  static final IntValue RHYTHM_TIME = ticks("battle_rhythm.lasts", 80);

  static final IntValue PULL_HITS = ticks("maelstrom.hits_to_pull", 5);
  static final IntValue PULL_WAIT = ticks("maelstrom.wait", 80);

  static final DoubleValue SOUL_SHARE = share("restless_souls.first_spirit", 0.5);
  static final IntValue SOUL_KILLS = ticks("restless_souls.most_spirits_in_a_row", 3);

  static final DoubleValue LEECH_HEAL = number("lifesteal.health", "2 is one heart", 1, 0, 20);
  static final IntValue LEECH_WAIT = ticks("lifesteal.wait", 40);
  static final IntValue LEECH_WAIT_BIG = ticks("lifesteal.wait_on_big_enemies", 80);

  static final DoubleValue EMBER_SHARE = share("ember_step.damage_per_second", 0.2);
  static final IntValue EMBER_TIME = ticks("ember_step.lasts", 60);

  static final DoubleValue STAND_BELOW = share("last_stand.below", 0.3);
  static final IntValue STAND_WAIT = ticks("last_stand.wait", 1800);

  static final ForgeConfigSpec SPEC = B.build();

  private static DoubleValue number(String path, String comment, double value, double least, double most) {
    return B.comment(comment).defineInRange(path, value, least, most);
  }

  private static DoubleValue share(String path, double value) {
    return B.defineInRange(path, value, 0, 10);
  }

  private static IntValue ticks(String path, int value) {
    return B.defineInRange(path, value, 0, 72000);
  }

  private Numbers() {}
}

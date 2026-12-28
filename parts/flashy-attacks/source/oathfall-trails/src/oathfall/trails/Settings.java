package oathfall.trails;

import net.minecraftforge.common.ForgeConfigSpec;

final class Settings {
    static final ForgeConfigSpec SPEC;
    static final ForgeConfigSpec.BooleanValue ON, OTHERS;
    static final ForgeConfigSpec.DoubleValue SECONDS, BRIGHTNESS, REACH;
    static {
        ForgeConfigSpec.Builder b = new ForgeConfigSpec.Builder();
        ON = b.comment("Weapons leave a trail when they swing.").define("trails", true);
        OTHERS = b.comment("Show the trails of other players too.").define("other_players", true);
        SECONDS = b.comment("How long a trail stays, in seconds.").defineInRange("seconds", 0.35, 0.05, 1);
        BRIGHTNESS = b.comment("1 is normal.").defineInRange("brightness", 1.0, 0.1, 3);
        REACH = b.comment("How far the trail reaches past the tip. 1 ends exactly at the tip.").defineInRange("reach", 1.2, 0.5, 3);
        SPEC = b.build();
    }
}

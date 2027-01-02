package oathfall.start;

import net.minecraft.core.Holder;
import net.minecraft.world.level.biome.Biome;

/** A place that keeps its own list of the land it likes, besides the one the game knows. */
public interface Land {
  boolean oathfall$likes(Holder<Biome> biome);
}

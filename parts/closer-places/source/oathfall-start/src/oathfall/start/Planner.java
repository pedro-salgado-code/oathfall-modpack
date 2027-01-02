package oathfall.start;

import java.util.Arrays;
import java.util.concurrent.CompletableFuture;
import net.minecraft.Util;
import net.minecraft.core.Holder;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.RandomState;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructureStart;

/** For the quest compass (quest_compass.js), which builds an early place near the player when the nearest is far away. */
public final class Planner {
  private static final ThreadLocal<Boolean> PLANNING = ThreadLocal.withInitial(() -> false);

  private Planner() {}

  /** True on the thread that is planning a place for the compass right now (MowzieLandMixin). */
  public static boolean planning() {
    return PLANNING.get();
  }

  /** Whether this is the kind of land on which the place stands by itself. */
  public static boolean likes(Structure structure, Holder<Biome> biome) {
    return structure instanceof Land land ? land.oathfall$likes(biome) : structure.m_226559_().m_203333_(biome);
  }

  /**
   * Plans a place on any kind of land without building it. Large places ask for the height of the bare land hundreds of times,
   * which takes up to 20 seconds here, so this runs where the game plans its own places: off the main thread.
   */
  public static CompletableFuture<StructureStart> plan(ServerLevel level, Structure structure, ChunkPos pos) {
    ChunkGenerator generator = level.m_7726_().m_8481_();
    return CompletableFuture.supplyAsync(() -> {
      PLANNING.set(true);
      try {
        return structure.m_226596_(level.m_9598_(), generator, generator.m_62218_(),
            level.m_7726_().m_214994_(), level.m_215082_(), level.m_7328_(), pos, 0, level, biome -> true);
      } finally {
        PLANNING.set(false);
      }
    }, Util.m_183991_());
  }

  /**
   * What is plainly wrong with 40 by 40 blocks of land ("water" or "steep"), or null. This is worked out from the world's shape,
   * so the land is not made for it, which would take seconds for each spot. The compass still looks at the real land afterwards.
   */
  public static CompletableFuture<String> glance(ServerLevel level, ChunkPos pos, int steep) {
    ChunkGenerator generator = level.m_7726_().m_8481_();
    RandomState random = level.m_7726_().m_214994_();
    return CompletableFuture.supplyAsync(() -> {
      int[] floor = new int[25];
      for (int i = 0; i < 25; i++) {
        int x = pos.f_45578_ * 16 + 8 + (i % 5 - 2) * 10, z = pos.f_45579_ * 16 + 8 + (i / 5 - 2) * 10;
        floor[i] = generator.m_214096_(x, z, Heightmap.Types.OCEAN_FLOOR_WG, level, random);
        if (floor[i] < generator.m_6337_() && generator.m_214096_(x, z, Heightmap.Types.WORLD_SURFACE_WG, level, random) > floor[i]) return "water";
      }
      Arrays.sort(floor);
      return floor[23] - floor[1] > steep ? "steep" : null;
    }, Util.m_183991_());
  }
}

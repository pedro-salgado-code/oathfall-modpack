package oathfall.start;

import java.util.concurrent.CompletableFuture;
import net.minecraft.Util;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructureStart;

/** For the quest compass (quest_compass.js), which builds an early place near the player when the nearest is far away. */
public final class Planner {
  private Planner() {}

  /**
   * Plans a place on any kind of land without building it. Large places ask for the height of the bare land hundreds of times,
   * which takes up to 20 seconds here, so this runs where the game plans its own places: off the main thread.
   */
  public static CompletableFuture<StructureStart> plan(ServerLevel level, Structure structure, ChunkPos pos) {
    ChunkGenerator generator = level.m_7726_().m_8481_();
    return CompletableFuture.supplyAsync(() -> structure.m_226596_(level.m_9598_(), generator, generator.m_62218_(),
        level.m_7726_().m_214994_(), level.m_215082_(), level.m_7328_(), pos, 0, level, biome -> true), Util.m_183991_());
  }
}

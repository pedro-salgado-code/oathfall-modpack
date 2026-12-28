package oathfall.visits;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.Registry;
import net.minecraft.core.SectionPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.TagKey;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructurePiece;
import net.minecraft.world.level.levelgen.structure.StructureStart;

public final class Visits {
  /** Places whose rooms are under the ground. Some of their rooms reach up to the grass. */
  private static final TagKey<Structure> UNDERGROUND =
      TagKey.m_203882_(Registries.f_256944_, new ResourceLocation("oathfall_visits", "underground"));

  /**
   * Better Mineshafts gives its entrance shaft a box of 49 by 49 blocks up to the top of the world. No buried room is
   * this tall. Only for buried places: Keep Kayra stands on the ground and is one real box of 250 blocks.
   */
  private static final int NOT_A_ROOM = 200;

  /** Blocks of ground or roof above the player's feet that make it "under the ground". */
  private static final int COVER = 4;

  /** Places whose danger title, and tougher monsters, stay under the ground. */
  private static final TagKey<Structure> BURIED =
      TagKey.m_203882_(Registries.f_256944_, new ResourceLocation("oathfall_visits", "buried"));

  /** How close to a room counts as being at the place. */
  private static final int NEAR = 8;

  /**
   * Some places are only a few blocks of air around their boss (Frostmaw's lair is 6 by 7, others are a single block),
   * so on the ground coming this close finds them.
   */
  private static final int SIGHT = 24;

  private static final int SIGHT_HEIGHT = 20;

  private Visits() {}

  public static boolean isNear(ServerLevel level, BlockPos feet, Holder<Structure> place) {
    if (place.m_203656_(UNDERGROUND)) return false;
    int x = feet.m_123341_(), y = feet.m_123342_(), z = feet.m_123343_();
    for (int cx = x - SIGHT >> 4; cx <= x + SIGHT >> 4; cx++) {
      for (int cz = z - SIGHT >> 4; cz <= z + SIGHT >> 4; cz++) {
        SectionPos chunk = SectionPos.m_123199_(new BlockPos(cx << 4, y, cz << 4));
        for (StructureStart start : level.m_215010_().m_220504_(chunk, place.m_203334_())) {
          for (StructurePiece piece : start.m_73602_()) {
            BoundingBox box = piece.m_73547_();
            if (x >= box.m_162395_() - SIGHT && x <= box.m_162399_() + SIGHT
                && z >= box.m_162398_() - SIGHT && z <= box.m_162401_() + SIGHT
                && y >= box.m_162396_() - SIGHT_HEIGHT && y <= box.m_162400_() + SIGHT_HEIGHT) return true;
          }
        }
      }
    }
    return false;
  }

  public static boolean isInside(ServerLevel level, BlockPos feet, Holder<Structure> place) {
    boolean buried = place.m_203656_(UNDERGROUND);
    if (buried && ground(level, feet) < feet.m_123342_() + COVER) return false;
    for (StructureStart start : level.m_215010_().m_220504_(SectionPos.m_123199_(feet), place.m_203334_())) {
      for (StructurePiece piece : start.m_73602_()) {
        BoundingBox box = piece.m_73547_();
        if ((!buried || box.m_71057_() < NOT_A_ROOM) && box.m_71051_(feet)) return true;
      }
    }
    return false;
  }

  /**
   * Dungeon Difficulty takes one box around the whole place. For a mineshaft that box reaches the sky, so the title
   * came up on the surface. For buried places it must also be under the ground and close to a room.
   */
  public static boolean isAt(ServerLevel level, BlockPos pos, StructureStart start) {
    Registry<Structure> places = level.m_9598_().m_175515_(Registries.f_256944_);
    boolean buried = places.m_203300_(places.m_7447_(start.m_226861_())).map(place -> place.m_203656_(BURIED)).orElse(false);
    if (!buried) return true;
    if (ground(level, pos) < pos.m_123342_() + COVER) return false;
    for (StructurePiece piece : start.m_73602_()) {
      BoundingBox box = piece.m_73547_();
      if (box.m_71057_() < NOT_A_ROOM && box.m_191961_(NEAR).m_71051_(pos)) return true;
    }
    return false;
  }

  /** The first height leaves out leaves and the second leaves out water, so neither a tree nor a lake is a roof. */
  private static int ground(ServerLevel level, BlockPos feet) {
    return Math.min(level.m_5452_(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, feet).m_123342_(), level.m_5452_(Heightmap.Types.OCEAN_FLOOR, feet).m_123342_());
  }
}

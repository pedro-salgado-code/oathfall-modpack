package oathfall.music;

import java.util.Set;
import net.minecraft.client.Minecraft;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.client.resources.sounds.SoundInstance;
import net.minecraft.client.sounds.SoundManager;
import net.minecraft.sounds.Music;
import net.minecraft.sounds.SoundEvent;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.loading.FMLEnvironment;

/**
 * Reactive Music switches the game's own music player off. Aquamirae (ice maze, Captain Cornelia) and Deeper and
 * Darker (the Otherside) play their music through it, so this plays theirs. config/ReactiveMusic.json5 keeps the
 * soundtrack quiet meanwhile. The m_ and f_ names are the game's names at run time.
 */
@Mod("oathfall_music")
public class OathfallMusic {
  private static final Set<String> MODS_WITH_OWN_MUSIC = Set.of("aquamirae", "deeperdarker");
  private static final int PAUSE = 600;

  private SoundInstance playing;
  private int pause;

  public OathfallMusic() {
    if (FMLEnvironment.dist == Dist.CLIENT) MinecraftForge.EVENT_BUS.addListener(this::tick);
  }

  private void tick(TickEvent.ClientTickEvent event) {
    if (event.phase != TickEvent.Phase.END) return;
    Minecraft game = Minecraft.m_91087_(); // getInstance
    SoundManager sounds = game.m_91106_(); // getSoundManager
    SoundEvent wanted = wanted(game);

    if (playing != null && (wanted == null || !playing.m_7904_().equals(wanted.m_11660_()))) {
      sounds.m_120399_(playing); // stop
      playing = null;
      pause = 0;
    }
    if (wanted == null) return;
    if (playing != null) {
      if (sounds.m_120403_(playing)) return; // isActive
      playing = null;
      pause = PAUSE;
    }
    if (pause-- > 0) return;
    playing = SimpleSoundInstance.m_119745_(wanted); // forMusic
    sounds.m_120367_(playing); // play
  }

  private static SoundEvent wanted(Minecraft game) {
    if (game.f_91073_ == null || game.f_91074_ == null) return null; // level, player
    Music music = game.m_91107_(); // getSituationalMusic
    if (music == null) return null;
    SoundEvent sound = music.m_263193_().m_203334_(); // getEvent().value()
    return MODS_WITH_OWN_MUSIC.contains(sound.m_11660_().m_135827_()) ? sound : null; // getLocation().getNamespace()
  }
}

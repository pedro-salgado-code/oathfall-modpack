package oathfall.aim;

import com.leon.saintsdragons.server.entity.base.DragonPartEntity;
import net.minecraftforge.fml.common.Mod;
import net.spell_engine.compat.MultipartEntityCompat;

@Mod("oathfall_aim")
public class OathfallAim {
    public OathfallAim() {
        // Spell Engine only knows the Ender Dragon's parts. This makes a Saint's Dragon part count as its dragon when
        // deciding who is friend or foe, so a tamed dragon stays safe from its owner's spells.
        MultipartEntityCompat.addResolver(e -> e instanceof DragonPartEntity part ? part.getDragonParent() : null);
    }
}

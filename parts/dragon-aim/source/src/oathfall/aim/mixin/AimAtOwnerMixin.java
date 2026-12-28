package oathfall.aim.mixin;

import java.util.ArrayList;
import java.util.List;
import net.minecraft.core.Holder;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraftforge.entity.PartEntity;
import com.leon.saintsdragons.server.entity.base.DragonPartEntity;
import net.spell_engine.internals.target.SpellTarget;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Saint's Dragons are hit on separate body parts. A spell aimed at a part arrived as "Missing target", because
 * the player's computer and the server numbered the part differently. Every dragon part is swapped for its dragon,
 * once, so effects such as freezing also take hold and an area spell hits a dragon one time. Other creatures with
 * parts, the Ender Dragon among them, already work and are left alone.
 */
@Mixin(value = SpellTarget.class, remap = false)
public class AimAtOwnerMixin {
    @Inject(method = "findTargets(Lnet/minecraft/world/entity/LivingEntity;Lnet/minecraft/core/Holder;Lnet/spell_engine/internals/target/SpellTarget$SearchResult;ZF)Lnet/spell_engine/internals/target/SpellTarget$SearchResult;",
            at = @At("RETURN"), cancellable = true)
    private static void oathfall$owners(LivingEntity caster, Holder<?> spell, SpellTarget.SearchResult previous, boolean filter, float range,
            CallbackInfoReturnable<SpellTarget.SearchResult> cir) {
        SpellTarget.SearchResult found = cir.getReturnValue();
        if (found.entities().stream().noneMatch(e -> e instanceof DragonPartEntity)) return;
        List<Entity> owners = new ArrayList<>();
        for (Entity entity : found.entities()) {
            Entity owner = entity instanceof DragonPartEntity && entity instanceof PartEntity<?> part ? part.getParent() : entity;
            if (owner != caster && !owners.contains(owner)) owners.add(owner);
        }
        cir.setReturnValue(new SpellTarget.SearchResult(owners, found.location()));
    }
}

package oathfall.visits.mixin;

import com.mojang.datafixers.util.Either;
import dev.ftb.mods.ftbquests.quest.TeamData;
import dev.ftb.mods.ftbquests.quest.task.StructureTask;
import java.util.stream.StreamSupport;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.TagKey;
import net.minecraft.world.level.levelgen.structure.Structure;
import oathfall.visits.Visits;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * The quest book only counts a visit inside the boxes of a place. Under the ground that is narrowed to real rooms, and on
 * the ground it is widened to anyone who comes close.
 */
@Mixin(value = StructureTask.class, remap = false)
public class StructureTaskMixin {
  @Shadow private Either<ResourceKey<Structure>, TagKey<Structure>> structure;

  @Inject(method = "canSubmit", at = @At("RETURN"), cancellable = true)
  private void oathfall$visit(TeamData team, ServerPlayer player, CallbackInfoReturnable<Boolean> result) {
    if (player.m_5833_()) return;
    boolean counted = result.getReturnValue();
    ServerLevel level = (ServerLevel) player.m_9236_();
    Registry<Structure> places = level.m_9598_().m_175515_(Registries.f_256944_);
    result.setReturnValue(structure.map(
        key -> counts(level, player.m_20183_(), places.m_246971_(key), counted),
        tag -> StreamSupport.stream(places.m_206058_(tag).spliterator(), false).anyMatch(place -> counts(level, player.m_20183_(), place, counted))));
  }

  private static boolean counts(ServerLevel level, BlockPos feet, Holder<Structure> place, boolean insideABox) {
    return insideABox && Visits.isInside(level, feet, place) || Visits.isNear(level, feet, place);
  }
}

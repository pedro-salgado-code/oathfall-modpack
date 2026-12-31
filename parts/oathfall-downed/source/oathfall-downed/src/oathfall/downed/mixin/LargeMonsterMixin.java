package oathfall.downed.mixin;

import java.util.UUID;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.saksolm.monsterexpansion.entity.custom.AbstractLargeMonster;
import oathfall.downed.OathfallDowned;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** The Rakoth and its relatives hunt whoever is highest on their own threat list. A downed player is skipped, so a standing friend is next. */
@Mixin(value = AbstractLargeMonster.class, remap = false)
public class LargeMonsterMixin {
  @Inject(method = "isThreatExcluded", at = @At("HEAD"), cancellable = true)
  private void oathfall$skipDowned(UUID who, CallbackInfoReturnable<Boolean> result) {
    if (OathfallDowned.isDown(((Entity) (Object) this).m_9236_().m_46003_(who))) result.setReturnValue(true);
  }

  @Inject(method = "findNthHighestThreat", at = @At("RETURN"), cancellable = true)
  private void oathfall$notDowned(int n, CallbackInfoReturnable<LivingEntity> result) {
    if (OathfallDowned.isDown(result.getReturnValue())) result.setReturnValue(null);
  }
}

package oathfall.races.mixin;

import net.elementary.races.LupineAbilities;
import net.elementary.races.talents.LupineTalentEffects;
import net.elementary.races.talents.TalentService;
import net.elementary.races.talents.TalentSpell;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.player.Player;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.ModifyArg;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Every howl also gives Strength I and at least Speed I. Effect levels count from 0, so 1 is level II. */
@Mixin(value = LupineAbilities.class, remap = false)
public class LupineMixin {
  private static final String POTION =
      "Lnet/elementary/races/talents/LupineTalentEffects;potion(Lnet/minecraft/world/entity/player/Player;Lnet/minecraft/world/effect/MobEffect;II)Z";

  @Inject(method = "howl", at = @At("RETURN"))
  private static void oathfall$hunt(Player player, CallbackInfoReturnable<Integer> found) {
    if (!LupineTalentEffects.lupine(player)) return;
    TalentSpell spell = TalentService.spell(player);
    int seconds = spell.integer(1);
    LupineTalentEffects.potion(player, MobEffects.f_19600_, seconds, 0);
    boolean hasOwnSpeed = spell.id().equals("predator_fury") || spell.id().equals("pack_howl");
    if (!hasOwnSpeed) LupineTalentEffects.potion(player, MobEffects.f_19596_, seconds, 0);
  }

  @ModifyArg(method = "howl", at = @At(value = "INVOKE", target = POTION, ordinal = 0), index = 3)
  private static int oathfall$furySpeed(int level) {
    return 1;
  }

  @ModifyArg(method = "howl", at = @At(value = "INVOKE", target = POTION, ordinal = 2), index = 3)
  private static int oathfall$packAbsorption(int level) {
    return 1;
  }

  @ModifyArg(method = "howl", at = @At(value = "INVOKE", target = POTION, ordinal = 4), index = 3)
  private static int oathfall$packAbsorptionAllies(int level) {
    return 1;
  }
}

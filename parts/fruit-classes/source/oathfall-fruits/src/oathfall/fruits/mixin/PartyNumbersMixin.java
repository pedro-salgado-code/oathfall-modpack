package oathfall.fruits.mixin;

import java.util.UUID;
import oathfall.fruits.MissionParty;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;
import spmovesets.spmovesets.movesets.reactions.DamageNumbers;
import spmovesets.spmovesets.party.PartyData;
import spmovesets.spmovesets.party.PartyManager;

/** The damage numbers of friends come from the mission party too. */
@Mixin(value = DamageNumbers.class, remap = false)
public class PartyNumbersMixin {
  @Redirect(method = "recipients", at = @At(value = "INVOKE", target = "Lspmovesets/spmovesets/party/PartyManager;getPartyOf(Ljava/util/UUID;)Lspmovesets/spmovesets/party/PartyData;"))
  private static PartyData oathfall$friends(PartyManager manager, UUID player) {
    return MissionParty.asFruitParty(player);
  }
}

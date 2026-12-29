package oathfall.fruits.mixin;

import java.util.UUID;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import oathfall.fruits.MissionParty;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import spmovesets.spmovesets.party.PartyManager;

/** Friends are the mission party. The mod's own party cannot be made any more. */
@Mixin(value = PartyManager.class, remap = false)
public class OnePartyMixin {
  @Inject(method = "areInSameParty", at = @At("HEAD"), cancellable = true)
  private void oathfall$together(UUID one, UUID other, CallbackInfoReturnable<Boolean> together) {
    together.setReturnValue(MissionParty.together(one, other));
  }

  @Inject(method = "isInParty", at = @At("HEAD"), cancellable = true)
  private void oathfall$member(UUID player, CallbackInfoReturnable<Boolean> member) {
    member.setReturnValue(MissionParty.of(player).isPresent());
  }

  @Inject(method = "createParty", at = @At("HEAD"), cancellable = true)
  private void oathfall$useTheOther(ServerPlayer player, CallbackInfoReturnable<Boolean> made) {
    player.sendSystemMessage(Component.translatable("oathfall_fruits.party"));
    made.setReturnValue(false);
  }
}

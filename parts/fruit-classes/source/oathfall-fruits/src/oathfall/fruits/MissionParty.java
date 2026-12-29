package oathfall.fruits;

import dev.ftb.mods.ftbteams.api.FTBTeamsAPI;
import dev.ftb.mods.ftbteams.api.Team;
import java.util.Optional;
import java.util.UUID;
import net.minecraft.server.level.ServerPlayer;
import net.minecraftforge.server.ServerLifecycleHooks;
import spmovesets.spmovesets.party.PartyData;

/** The party that shares missions (FTB Teams), which also says who a fruit's healing reaches. */
public class MissionParty {
  public static Optional<Team> of(UUID player) {
    if (!FTBTeamsAPI.api().isManagerLoaded()) return Optional.empty();
    return FTBTeamsAPI.api().getManager().getTeamForPlayerID(player).filter(Team::isPartyTeam);
  }

  public static boolean together(UUID one, UUID other) {
    return of(one).filter(team -> team.getMembers().contains(other)).isPresent();
  }

  /** The same party in the mod's own form. */
  public static PartyData asFruitParty(UUID id) {
    ServerPlayer player = ServerLifecycleHooks.getCurrentServer().getPlayerList().getPlayer(id);
    Optional<Team> team = of(id);
    if (player == null || team.isEmpty()) return null;
    PartyData party = new PartyData(player, Integer.MAX_VALUE);
    team.get().getMembers().forEach(party::addMember);
    return party;
  }
}

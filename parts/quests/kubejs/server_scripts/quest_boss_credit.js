// FTB Quests credits a kill only to the player who lands the last hit. Some bosses (Infernal Dragon) finish
// their own death animation, so nobody gets credit, and in a group the others miss out.
// This credits "defeat 1" missions to everyone within 64 blocks. It works for every act without extra setup.
const QuestFile = Java.loadClass('dev.ftb.mods.ftbquests.quest.ServerQuestFile')
const QuestKillTask = Java.loadClass('dev.ftb.mods.ftbquests.quest.task.KillTask')
const QuestStructureTask = Java.loadClass('dev.ftb.mods.ftbquests.quest.task.StructureTask')

function questCredit(server, dead) {
  server.players.filter(p => p.level.dimension == dead.level.dimension && p.distanceToEntitySqr(dead) < 4096).forEach(p => {
    const team = QuestFile.INSTANCE['getOrCreateTeamData(net.minecraft.world.entity.Entity)'](p)
    QuestFile.INSTANCE.collect(QuestKillTask).forEach(task => {
      if (task.getMaxProgress() != 1 || !team.canStartTasks(task.getQuest()) || team.getProgress(task) >= 1) return
      task.kill(team, dead)
      // Beating a boss also finds its place: a boss that left its lair would otherwise leave that half of the mission open.
      if (team.getProgress(task) >= 1) QuestFile.INSTANCE.collect(QuestStructureTask).forEach(place => {
        if (place.getQuest() == task.getQuest()) team.setProgress(place, place.getMaxProgress())
      })
    })
  })
}

EntityEvents.death(event => {
  if (event.entity.living && !event.entity.player) questCredit(event.server, event.entity)
})

// The Yeti vanishes without dying as far as the game knows, but its killer still gets the kill in their statistics.
// build_quests.py makes an advancement for each boss in SILENT_BOSSES that runs this command as the killer.
ServerEvents.commandRegistry(event => {
  const C = event.commands, A = event.arguments
  event.register(C.literal('quest_credit').requires(s => s.hasPermission(2)).then(C.argument('boss', A.RESOURCE_LOCATION.create(event)).executes(ctx => {
    const player = ctx.source.playerOrException
    const boss = player.level.createEntity(String(A.RESOURCE_LOCATION.getResult(ctx, 'boss')))
    boss.setPosition(player.x, player.y, player.z)
    questCredit(ctx.source.server, boss)
    return 1
  })))
})

// Keeps the list of acts open on the left the first time a player joins. They can still unpin it.
const PinnedMessage = Java.loadClass('dev.ftb.mods.ftbquests.net.ToggleChapterPinnedResponseMessage')
const QuestBook = Java.loadClass('dev.ftb.mods.ftbquests.quest.ServerQuestFile')

PlayerEvents.loggedIn(event => {
  const player = event.player
  if (player.persistentData.getBoolean('quest_menu_pinned')) return
  event.server.scheduleInTicks(60, () => {
    const team = QuestBook.INSTANCE['getOrCreateTeamData(net.minecraft.world.entity.Entity)'](player)
    team.setChapterPinned(player, true)
    new PinnedMessage(true)['sendTo(net.minecraft.server.level.ServerPlayer)'](player)
    player.persistentData.putBoolean('quest_menu_pinned', true)
  })
})

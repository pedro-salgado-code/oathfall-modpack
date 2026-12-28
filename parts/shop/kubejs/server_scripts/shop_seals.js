// A boss seal is a renamed spawn egg. On a monster spawner it would make a machine that never stops giving that boss.
BlockEvents.rightClicked('minecraft:spawner', event => {
  if (event.item.nbt && event.item.nbt.oathfall_seal) {
    event.player.setStatusMessage('A seal only works on open ground.')
    event.cancel()
  }
})
// The game gives a creature the name of its egg. The boss should not be called "Seal of the Yeti".
EntityEvents.spawned(event => {
  const name = event.entity.customName
  if (name && name.string.startsWith('Seal of ')) event.entity.customName = null
})

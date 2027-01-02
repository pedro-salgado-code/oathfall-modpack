// After a short hang of the server or the connection, the server takes a flying player for a cheater, pulls them back and their speed is gone.
// This turns that check off, once per world, so an operator can turn it on again with /gamerule.
ServerEvents.loaded(event => {
  const data = event.server.persistentData
  if (data.getBoolean('wings_keep_speed')) return
  event.server.runCommandSilent('gamerule disableElytraMovementCheck true')
  data.putBoolean('wings_keep_speed', true)
})

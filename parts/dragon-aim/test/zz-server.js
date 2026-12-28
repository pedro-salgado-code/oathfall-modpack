ServerEvents.commandRegistry(e => {
  e.register(e.commands.literal('zz').executes(c => {
    let n = 0
    c.source.server.getAllLevels().forEach(l => l.getEntities().forEach(en => { if (!en.isPlayer()) { en.discard(); n++ } }))
    console.info('zz removed ' + n)
    return 1
  }))
})

// test only: how long each tagged body stays, and whether it gets up again
let gwList = []
ServerEvents.commandRegistry(event => {
  event.register(event.commands.literal('gibwatch').executes(ctx => {
    gwList = []
    ctx.source.level.getAllEntities().forEach(e => { if (e.tags.contains('t')) gwList.push({ e: e, dead: 0, gone: false, up: false, tag: [String(e.tags)] + '' }) })
    return 1
  }))
  event.register(event.commands.literal('gibtypes').executes(ctx => {
    let l = []
    ctx.source.level.getAllEntities().forEach(e => { if (!e.isPlayer() && e.type != 'minecraft:item' && e.type != 'minecraft:experience_orb') l.push(String(e.type)) })
    JsonIO.write('kubejs/gibtypes.json', { l: l })
    return 1
  }))
  event.register(event.commands.literal('gibclear').executes(ctx => {
    let all = []
    ctx.source.level.getAllEntities().forEach(e => { if (!e.isPlayer()) all.push(e) })
    all.forEach(e => e.discard())
    gwList = []
    return 1
  }))
  event.register(event.commands.literal('gibanswer').executes(ctx => {
    JsonIO.write('kubejs/gibwatch.json', { list: gwList.map(w => ({ tag: w.tag, dead: w.dead, gone: w.gone, up: w.up, hp: w.e.health })) })
    return 1
  }))
})
ServerEvents.tick(event => {
  gwList.forEach(w => {
    if (w.gone) return
    if (w.e.isRemoved()) { w.gone = true; return }
    if (w.e.health <= 0) w.dead++
    else if (w.dead > 0) w.up = true
  })
})

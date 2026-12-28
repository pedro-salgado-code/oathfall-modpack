// Test only, never shipped. /elite_probe reads kubejs/elite-question.js text and writes the answer.
ServerEvents.commandRegistry(event => {
  event.register(event.commands.literal('elite_probe').requires(s => s.hasPermission(2)).executes(ctx => {
    const server = ctx.source.server, q = JsonIO.read('kubejs/elite-question.json')
    let out
    try { out = ELITE_PROBES[String(q.ask)](server, q) } catch (err) { out = { error: String(err) + ' ' + err.stack } }
    JsonIO.write('kubejs/elite-answer.json', { result: out })
    return 1
  }))
})
const ELITE_PROBES = {
  alive: () => Object.keys(eliteAlive).map(id => { let m = eliteAlive[id]; return { name: m.customName.string, kind: String(m.type), x: m.x, y: m.y, z: m.z, health: m.health, max: m.maxHealth, tag: String(m.persistentData.getCompound('oathfall_elite')), target: m.target == null ? null : String(m.target.name.string), dead: !m.isAlive() } }),
  // is this the kind of night on which no elite may come?
  unwelcome: server => server.players.map(p => eliteUnwelcome(p.level, p)),
  big: server => {
    const out = []
    server.players.forEach(p => p.level.getEntitiesWithin(p.boundingBox.inflate(48)).forEach(e => { if (e.isLiving() && e.maxHealth >= 100) out.push(String(e.type) + ' ' + e.maxHealth) }))
    const f = EliteMC.Celestials.lunarForecastWorldData(server.overworld())
    return { big: out, moon: f.isPresent() && f.get().isEventActive() ? String(f.get().currentLunarEventHolder().unwrapKey().get().location()) : null }
  },
  clear: () => { Object.keys(eliteAlive).forEach(id => eliteAlive[id].discard()) },
  due: server => { server.players.forEach(p => setEliteClock(p, 0)) },
  clock: server => server.players.map(p => ({ act: eliteAct(p), now: p.stats.playTime, due: eliteDue(p), at: eliteClocks(server).getInt(String(p.uuid)), health: p.health, effects: String(p.activeEffects) })),
  loot: (server, q) => {
    const out = {}
    for (let act = 1; act <= 6; act++) {
      let got = {}, table = server.getLootData().getLootTable(new EliteMC.RL('rpgpack:chests/act_' + act + '_treasure'))
      for (let i = 0; i < q.rolls; i++) table.getRandomItems(new EliteMC.LootParams(server.overworld()).withParameter(EliteMC.LootParam.ORIGIN, server.overworld().sharedSpawnPos.center).create(EliteMC.LootSets.CHEST)).forEach(s => { got[s.id] = (got[s.id] || 0) + 1 })
      out[act] = got
    }
    return out
  },
  hurt: (server, q) => { Object.keys(eliteAlive).forEach(id => { eliteAlive[id].attack(server.overworld().damageSources().playerAttack(server.players[0]), q.amount) }) }
}

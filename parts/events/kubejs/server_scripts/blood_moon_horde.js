// On a blood moon a horde of the pack's own monsters hunts every player in the Overworld, once per night.
// Tables and biome tags come from parts/events/source/build_hordes.py.
const BloodMoon = {
  Celestials: Java.loadClass('dev.corgitaco.enhancedcelestials2core.EnhancedCelestials'),
  Hordes: Java.loadClass('net.smileycorp.hordes.hordeevent.capability.HordeSavedData'),
  Tables: Java.loadClass('net.smileycorp.hordes.hordeevent.data.HordeTableLoader'),
  Quests: Java.loadClass('dev.ftb.mods.ftbquests.quest.ServerQuestFile'),
  Quest: Java.loadClass('dev.ftb.mods.ftbquests.quest.Quest'),
  RL: Java.loadClass('net.minecraft.resources.ResourceLocation'),
  Heightmap: Java.loadClass('net.minecraft.world.level.levelgen.Heightmap$Types')
}
const MOONS = {
  'enhancedcelestials2defaultlunarevents:blood_moon': { waves: 4, rare: 1 },
  'enhancedcelestials2defaultlunarevents:super_blood_moon': { waves: 6, rare: 2 }
}
const LANDS = ['snow', 'dry', 'wet', 'forest', 'plains']
// Finishing the last boss mission of Acts 1, 2 and 4 makes the hordes stronger.
const ACT_ENDS = ['5625B3A852FAB433', '4B444E4978974855', '0BDB247A2A76E166']
const STRENGTH = {
  1: { monsters: 6, rare: 0 },
  2: { monsters: 8, rare: 0.1 },
  3: { monsters: 10, rare: 0.2 },
  4: { monsters: 12, rare: 0.3 }
}
const FIRST = 14000, LAST = 19000, DAWN = 23000, BETWEEN = 1200
const RARE_WAVE = 3, SAFE_PLAYTIME = 72000, TOGETHER = 100

function moonNow(level) {
  const forecast = BloodMoon.Celestials.lunarForecastWorldData(level)
  if (!forecast.isPresent() || !forecast.get().isEventActive()) return null
  return MOONS[String(forecast.get().currentLunarEventHolder().unwrapKey().get().location())] || null
}

function strengthOf(player) {
  const team = BloodMoon.Quests.INSTANCE['getOrCreateTeamData(net.minecraft.world.entity.Entity)'](player)
  let done = 0
  BloodMoon.Quests.INSTANCE.collect(BloodMoon.Quest).forEach(q => {
    if (ACT_ENDS.includes(String(q.getCodeString())) && team.isCompleted(q)) done++
  })
  return 1 + done
}

function landOf(level, player) {
  const top = level.getHeightmapPos(BloodMoon.Heightmap.MOTION_BLOCKING, player.blockPosition())
  const tags = level.getBiome(top).tags().map(t => String(t.location())).toList()
  return LANDS.find(l => tags.contains('oathfall_events:' + l)) || 'plains'
}

function tableOf(name) { return BloodMoon.Tables.INSTANCE.getTable(new BloodMoon.RL('oathfall_events', name)) }

function hordeOf(hordes, player) { return hordes['getEvent(net.minecraft.server.level.ServerPlayer)'](player) }

function startHorde(player, horde, moon, land, strength, rareTick) {
  horde.setSpawntable(tableOf(land + '_' + strength))
  const data = horde.getSpawnData()
  data.setSpawnAmount(STRENGTH[strength].monsters)
  data.setSpawnInterval(BETWEEN)
  data.setSpawnDuration(BETWEEN * moon.waves)
  data.setStartMessage('The blood moon has found you. A horde is coming!')
  data.setEndMessage('The horde is breaking up. You made it.')
  horde.tryStartEvent(player, -1, true)
  player.persistentData.putInt('oathfall_rare_at', rareTick)
}

function spawnRare(player, horde, land) {
  const data = horde.getSpawnData(), usual = data.getTable()
  data.setTable(tableOf(land + '_rare'))
  horde.spawnWave(player, 1)
  data.setTable(usual)
  player.tell(Text.red('Something far worse walks with this horde...'))
}

ServerEvents.tick(event => {
  const server = event.server
  if (server.tickCount % 20 != 0) return
  const level = server.overworld()
  // The waves count game ticks, and the sun can be slower than those (parts/long-days). So the rare monster counts game ticks too.
  const time = level.dayTime() % 24000, night = Math.floor(level.dayTime() / 24000)
  const hordes = BloodMoon.Hordes.getData(level)
  const here = server.players.filter(p => String(p.level.dimension) == 'minecraft:overworld' && !p.isCreative() && !p.isSpectator())

  here.forEach(p => {
    const horde = hordeOf(hordes, p)
    if (!horde.isActive()) return
    // Someone who left during the night must not meet the rest of the horde in daylight.
    if (time < FIRST || time > DAWN) { horde.stopEvent(p, true); return }
    const rareAt = p.persistentData.getInt('oathfall_rare_at')
    if (rareAt > 0 && level.getLevelData().getGameTime() >= rareAt) {
      p.persistentData.putInt('oathfall_rare_at', 0)
      spawnRare(p, horde, landOf(level, p))
    }
  })

  if (time < FIRST || time > LAST) return
  const moon = moonNow(level)
  if (moon == null) return
  const seen = server.persistentData.getCompound('oathfall_blood_moon')
  const rolled = []
  here.forEach(p => {
    const id = String(p.uuid)
    if (seen.contains(id) && seen.getInt(id) == night) return
    if (p.stats.playTime < SAFE_PLAYTIME) return
    seen.putInt(id, night)
    const strength = strengthOf(p)
    // Friends standing together share one chance of a rare monster.
    const shared = rolled.some(o => o.distanceToSqr(p) < TOGETHER * TOGETHER)
    rolled.push(p)
    const rare = !shared && Math.random() < STRENGTH[strength].rare * moon.rare
    startHorde(p, hordeOf(hordes, p), moon, landOf(level, p), strength, rare ? level.getLevelData().getGameTime() + BETWEEN * (RARE_WAVE - 1) + 200 : 0)
  })
  server.persistentData.put('oathfall_blood_moon', seen)
})

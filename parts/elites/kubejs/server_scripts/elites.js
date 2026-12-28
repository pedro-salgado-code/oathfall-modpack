// Now and then one normal monster near a player is an elite: a few special powers, more health, harder hits, better loot.
// Hits and what they do are in startup_scripts/elite_hits.js. All numbers to tune are in the four tables below.
const EliteMC = {
  Quests: Java.loadClass('dev.ftb.mods.ftbquests.quest.ServerQuestFile'),
  Quest: Java.loadClass('dev.ftb.mods.ftbquests.quest.Quest'),
  Celestials: Java.loadClass('dev.corgitaco.enhancedcelestials2core.EnhancedCelestials'),
  Attributes: Java.loadClass('net.minecraft.world.entity.ai.attributes.Attributes'),
  Tag: Java.loadClass('net.minecraft.nbt.CompoundTag'),
  RL: Java.loadClass('net.minecraft.resources.ResourceLocation'),
  LootParams: Java.loadClass('net.minecraft.world.level.storage.loot.LootParams$Builder'),
  LootSets: Java.loadClass('net.minecraft.world.level.storage.loot.parameters.LootContextParamSets'),
  LootParam: Java.loadClass('net.minecraft.world.level.storage.loot.parameters.LootContextParams')
}

// The last boss mission of Acts 1 to 5, in order. Finishing it brings the next act's elites.
const ELITE_ACT_ENDS = ['5625B3A852FAB433', '4B444E4978974855', '0C612FB3A301557B', '0BDB247A2A76E166', '6A288E541DCF757C']

// health: about a quarter of a boss of that act. hit: about 60% of a boss hit, before armor.
// gear: chance of one roll of the act's treasure chest list.
const ELITE_ACTS = [null,
  { health: 60, hit: 7, powers: 1, coins: 1, gear: 0.4 },
  { health: 85, hit: 10, powers: 2, coins: 1, gear: 0.4 },
  { health: 110, hit: 14, powers: 2, coins: 2, gear: 0.4 },
  { health: 150, hit: 16, powers: 2, coins: 2, gear: 0.35 },
  { health: 190, hit: 17, powers: 3, coins: 3, gear: 0.25 },
  { health: 250, hit: 19, powers: 3, coins: 3, gear: 0.2 }
]

// Playing time in ticks. 72000 is one hour.
const ELITE_PACE = { first: 24000, least: 18000, most: 30000, again: 2400, near: 48, height: 16, friends: 64 }

// first: earliest act. not: powers that would be unfair together.
const ELITE_POWERS = {
  swift: { word: 'Swift', first: 1, not: ['frost', 'blink'], look: 'minecraft:cloud', tip: 'It is faster than you.' },
  vampire: { word: 'Vampiric', first: 1, not: ['stone'], look: 'minecraft:damage_indicator', tip: 'It heals when it hits.' },
  frost: { word: 'Frostbound', first: 1, not: ['swift'], look: 'minecraft:snowflake', tip: 'Its hits slow you.' },
  venom: { word: 'Venomous', first: 1, not: [], look: 'minecraft:item_slime', tip: 'Its hits poison.' },
  fire: { word: 'Burning', first: 1, not: [], look: 'minecraft:flame', tip: 'Its hits burn.' },
  stone: { word: 'Stoneskin', first: 1, not: ['vampire'], look: 'minecraft:crit', tip: 'Tough until half health.' },
  leader: { word: 'Warlord', first: 1, not: [], look: 'minecraft:angry_villager', tip: 'Calls help at half health.' },
  volatile: { word: 'Volatile', first: 2, not: [], look: 'minecraft:smoke', tip: 'Explodes after death.' },
  blink: { word: 'Blinking', first: 2, not: ['swift'], look: 'minecraft:portal', tip: 'It teleports.' },
  storm: { word: 'Stormcalling', first: 2, not: [], look: 'minecraft:electric_spark', tip: 'Run from the sparks.' }
}

// Ordinary monsters only. No spiders (Pedro wants no big ones) and no creepers. Value: earliest act.
const ELITE_KINDS = {
  'minecraft:zombie': 1, 'minecraft:husk': 1, 'minecraft:skeleton': 1, 'minecraft:stray': 1, 'minecraft:wither_skeleton': 1, 'minecraft:blaze': 1,
  'variantsandventures:gelid': 1, 'variantsandventures:thicket': 1, 'variantsandventures:verdant': 1,
  'threateningly_mobs:mega_aphid': 1, 'threateningly_mobs:forest_drake': 1, 'threateningly_mobs:nibbler': 1, 'threateningly_mobs:sandworm': 1, 'threateningly_mobs:snow_servent': 1,
  'threateningly_mobs:frostbite': 2, 'threateningly_mobs:fire_lizard': 2, 'threateningly_mobs:dracoscorpius': 2, 'threateningly_mobs:tall_mouse': 2,
  'deeperdarker:shattered': 4
}
// The End has almost nothing else. They only fight players who look at them or hit them.
const ELITE_END_KINDS = ['minecraft:enderman', 'endermanoverhaul:end_enderman', 'endermanoverhaul:end_islands_enderman']

const eliteAlive = {}   // uuid -> monster, rebuilt when its land loads

function eliteAct(player) {
  const team = EliteMC.Quests.INSTANCE['getOrCreateTeamData(net.minecraft.world.entity.Entity)'](player)
  const done = []
  EliteMC.Quests.INSTANCE.collect(EliteMC.Quest).forEach(q => {
    let id = String(q.getCodeString())
    if (ELITE_ACT_ENDS.includes(id) && team.isCompleted(q)) done.push(id)
  })
  let act = 1
  while (act <= 5 && done.includes(ELITE_ACT_ENDS[act - 1])) act++
  return act
}

function eliteClocks(server) { return server.persistentData.getCompound('oathfall_elites') }

function setEliteClock(player, playTime) {
  const clocks = eliteClocks(player.server)
  clocks.putInt(String(player.uuid), playTime)
  player.server.persistentData.put('oathfall_elites', clocks)
}

function eliteDue(player) {
  if (player.isCreative() || player.isSpectator()) return false
  const clocks = eliteClocks(player.server), id = String(player.uuid)
  return player.stats.playTime >= (clocks.contains(id) ? clocks.getInt(id) : ELITE_PACE.first)
}

function eliteWithin(p, x, y, z, range) {
  return Math.pow(p.x - x, 2) + Math.pow(p.y - y, 2) + Math.pow(p.z - z, 2) < range * range
}

function eliteFriends(entity, range) {
  return entity.server.players.filter(p => p.level.dimension == entity.level.dimension && p.distanceToEntitySqr(entity) < range * range)
}

// Blood moons bring their own danger, and a boss fight needs no guests. A boss is something big that is after a player, not a tamed or wild dragon.
function eliteUnwelcome(level, entity) {
  const forecast = EliteMC.Celestials.lunarForecastWorldData(level)
  if (forecast.isPresent() && forecast.get().isEventActive() && String(forecast.get().currentLunarEventHolder().unwrapKey().get().location()).includes('blood')) return true
  let boss = false
  level.getEntitiesWithin(entity.boundingBox.inflate(ELITE_PACE.near)).forEach(e => { if (e.isLiving() && e.maxHealth >= 200 && e.target != null && e.target.isPlayer()) boss = true })
  return boss
}

function rollElitePowers(act, count) {
  const chosen = []
  const names = Object.keys(ELITE_POWERS).filter(n => ELITE_POWERS[n].first <= act)
  while (chosen.length < count) {
    let left = names.filter(n => !chosen.includes(n) && !chosen.some(c => ELITE_POWERS[c].not.includes(n)))
    chosen.push(left[Math.floor(Math.random() * left.length)])
  }
  return chosen
}

function makeElite(mob, act, powers, players) {
  const plan = ELITE_ACTS[act], tag = new EliteMC.Tag()
  tag.putInt('act', act)
  tag.putFloat('hit', plan.hit)
  tag.putString('powers', powers.join(','))
  const plain = mob.name.string
  mob.persistentData.put('oathfall_elite', tag)
  mob.setCustomName(Text.of(powers.map(n => ELITE_POWERS[n].word).join(' ') + ' ' + plain).gold())
  const health = mob.getAttribute(EliteMC.Attributes.MAX_HEALTH)
  health.setBaseValue(health.getBaseValue() * Math.max(plan.health * (1 + 0.5 * (players - 1)) / mob.maxHealth, 1.5))
  mob.setHealth(mob.maxHealth)
  if (powers.includes('swift')) {
    let speed = mob.getAttribute(EliteMC.Attributes.MOVEMENT_SPEED)
    speed.setBaseValue(speed.getBaseValue() * 1.3)
  }
  if (powers.includes('fire')) mob.potionEffects.add('minecraft:fire_resistance', -1, 0, true, false)
  // Only the picture grows. A bigger body would get stuck in two-block tunnels.
  ;['model_width', 'model_height'].forEach(s => mob.server.runCommandSilent(`scale set pehkui:${s} 1.25 ${mob.uuid}`))
  eliteAlive[String(mob.uuid)] = mob
}

Object.keys(ELITE_KINDS).concat(ELITE_END_KINDS).forEach(kind => {
  EntityEvents.checkSpawn(kind, event => {
    if (String(event.type) != 'NATURAL') return   // no spawners, eggs, hordes or raids
    const mob = event.entity, level = event.level
    if (ELITE_END_KINDS.includes(kind) && String(level.dimension) != 'minecraft:the_end') return
    const near = event.server.players.filter(p => p.level.dimension == level.dimension && Math.abs(p.y - event.y) < ELITE_PACE.height
      && eliteWithin(p, event.x, event.y, event.z, ELITE_PACE.near) && eliteDue(p))
    if (near.length == 0) return
    const uuid = mob.uuid, act = eliteAct(near[0])
    if ((ELITE_KINDS[kind] || 1) > act) return
    // Later, because other mods may still replace the monster or set its health while it appears.
    event.server.scheduleInTicks(5, () => {
      const there = level.getEntity(uuid)
      if (there == null || !there.isAlive() || !eliteDue(near[0]) || eliteUnwelcome(level, there)) return
      const friends = eliteFriends(there, ELITE_PACE.friends)
      makeElite(there, act, rollElitePowers(act, ELITE_ACTS[act].powers), Math.max(1, friends.length))
      friends.concat([near[0]]).forEach(p => setEliteClock(p, p.stats.playTime + ELITE_PACE.least + Math.floor(Math.random() * (ELITE_PACE.most - ELITE_PACE.least))))
      there.persistentData.getCompound('oathfall_elite').putString('for', String(near[0].uuid))
    })
  })
})

EntityEvents.spawned(event => {
  if (event.entity.persistentData.contains('oathfall_elite')) eliteAlive[String(event.entity.uuid)] = event.entity
})

function eliteStorm(mob, target, hit) {
  const level = mob.level, x = target.x, y = target.y, z = target.z
  for (let i = 0; i < 6; i++) {
    mob.server.scheduleInTicks(i * 5, () => level.spawnParticles('minecraft:electric_spark', true, x, y + 0.2, z, 1.2, 0.1, 1.2, 25, 0.02))
  }
  level.playSound(null, x, y, z, 'minecraft:block.beacon.power_select', 'hostile', 1, 1.6)
  mob.server.scheduleInTicks(32, () => {
    if (!mob.isAlive()) return
    const bolt = level.createEntity('minecraft:lightning_bolt')
    bolt.setVisualOnly(true)
    bolt.setPosition(x, y, z)
    bolt.spawn()
    mob.server.players.forEach(p => { if (p.level.dimension == level.dimension && eliteWithin(p, x, y, z, 2.5)) p.attack(level.damageSources().mobAttack(mob), hit) })
  })
}

function eliteBlink(mob, target) {
  const level = mob.level, angle = Math.random() * 6.28
  level.spawnParticles('minecraft:reverse_portal', true, mob.x, mob.y + 1, mob.z, 0.4, 0.8, 0.4, 40, 0.05)
  if (mob.randomTeleport(target.x + Math.cos(angle) * 2.5, target.y, target.z + Math.sin(angle) * 2.5, true)) {
    level.playSound(null, mob.x, mob.y, mob.z, 'minecraft:entity.enderman.teleport', 'hostile', 1, 0.8)
  }
}

function eliteHelp(mob) {
  const level = mob.level
  level.playSound(null, mob.x, mob.y, mob.z, 'minecraft:entity.ravager.roar', 'hostile', 1.2, 1.2)
  for (let i = 0; i < 2; i++) {
    let helper = level.createEntity(String(mob.type))
    helper.setPosition(mob.x, mob.y, mob.z)
    helper.finalizeSpawn(level, level.getCurrentDifficultyAt(mob.blockPosition()), 'mob_summoned', null, null)
    helper.spawn()
    helper.setTarget(mob.target)
  }
}

function eliteTick(mob, now) {
  const elite = mob.persistentData.getCompound('oathfall_elite')
  const powers = String(elite.getString('powers')).split(',')
  const near = eliteFriends(mob, 32)
  if (near.length == 0) return
  powers.forEach(n => mob.level.spawnParticles(ELITE_POWERS[n].look, false, mob.x, mob.y + mob.bbHeight * 0.6, mob.z, 0.4, 0.6, 0.4, 8, 0.02))

  if (mob.health < mob.maxHealth / 2 && !elite.getBoolean('half')) {
    elite.putBoolean('half', true)
    if (powers.includes('leader')) eliteHelp(mob)
    if (powers.includes('stone')) {
      mob.level.playSound(null, mob.x, mob.y, mob.z, 'minecraft:entity.iron_golem.damage', 'hostile', 1.2, 0.8)
      mob.level.spawnParticles('minecraft:explosion', true, mob.x, mob.y + 1, mob.z, 0.3, 0.3, 0.3, 4, 0)
    }
  }
  const target = mob.target
  if (target == null || !target.isPlayer()) return
  if (!elite.getBoolean('met')) {
    elite.putBoolean('met', true)
    near.forEach(p => {
      p.displayClientMessage(Text.gold('Elite! ').append(Text.white(powers.map(n => ELITE_POWERS[n].tip).join(' '))), true)
      p.playNotifySound('minecraft:entity.evoker.prepare_attack', 'hostile', 0.8, 0.8)
    })
  }
  const away = mob.distanceToEntitySqr(target)
  if (powers.includes('storm') && now >= elite.getLong('storm_at') && away < 400) {
    elite.putLong('storm_at', now + 160)
    eliteStorm(mob, target, elite.getFloat('hit'))
  }
  if (powers.includes('blink') && now >= elite.getLong('blink_at') && away > 25 && away < 576) {
    elite.putLong('blink_at', now + 160)
    eliteBlink(mob, target)
  }
}

ServerEvents.tick(event => {
  if (event.server.tickCount % 10 != 0) return
  Object.keys(eliteAlive).forEach(id => {
    let mob = eliteAlive[id]
    if (!mob.isRemoved() && mob.isAlive()) { eliteTick(mob, mob.level.time); return }
    delete eliteAlive[id]
    // It vanished or died without a fight, so the player it came for meets another one soon.
    if (String(mob.removalReason) == 'DISCARDED' || mob.persistentData.getBoolean('oathfall_wasted')) {
      let owner = String(mob.persistentData.getCompound('oathfall_elite').getString('for'))
      event.server.players.forEach(p => { if (String(p.uuid) == owner) setEliteClock(p, p.stats.playTime + ELITE_PACE.again) })
    }
  })
})

function dropEliteLoot(mob, player) {
  const act = eliteAct(player), plan = ELITE_ACTS[act], level = mob.level
  mob.block.popItem(Item.of('kubejs:oath_coin', plan.coins))
  if (Math.random() >= plan.gear) return
  const table = mob.server.getLootData().getLootTable(new EliteMC.RL('rpgpack:chests/act_' + act + '_treasure'))
  const params = new EliteMC.LootParams(level).withParameter(EliteMC.LootParam.ORIGIN, mob.position())
  table.getRandomItems(params.create(EliteMC.LootSets.CHEST)).forEach(stack => mob.block.popItem(stack))
}

EntityEvents.death(event => {
  const mob = event.entity
  if (!mob.persistentData.contains('oathfall_elite')) return
  const elite = mob.persistentData.getCompound('oathfall_elite')
  const killer = mob.getKillCredit()
  if (killer == null || !killer.isPlayer()) { mob.persistentData.putBoolean('oathfall_wasted', true); return }
  // One share for every player in the fight.
  const fighters = eliteFriends(mob, 32)
  if (fighters.length == 0) fighters.push(killer)
  fighters.forEach(p => dropEliteLoot(mob, p))

  if (!String(elite.getString('powers')).includes('volatile')) return
  const level = mob.level, x = mob.x, y = mob.y, z = mob.z, hit = elite.getFloat('hit')
  level.playSound(null, x, y, z, 'minecraft:entity.creeper.primed', 'hostile', 1.5, 0.7)
  for (let i = 0; i < 6; i++) event.server.scheduleInTicks(i * 5, () => level.spawnParticles('minecraft:flame', true, x, y + 0.3, z, 1.4, 0.1, 1.4, 25, 0.02))
  event.server.scheduleInTicks(32, () => {
    level.spawnParticles('minecraft:explosion_emitter', true, x, y + 0.5, z, 0, 0, 0, 1, 0)
    level.playSound(null, x, y, z, 'minecraft:entity.generic.explode', 'hostile', 1.5, 1)
    event.server.players.forEach(p => { if (p.level.dimension == level.dimension && eliteWithin(p, x, y, z, 3)) p.attack(level.damageSources().mobAttack(mob), hit) })
  })
})

// For trying them out, cheats only: /elite, /elite <act>, /elite <act> <monster> <power,power>
ServerEvents.commandRegistry(event => {
  const C = event.commands, A = event.arguments
  const spawn = (ctx, act, kind, powers) => {
    const player = ctx.source.playerOrException
    const mob = player.level.createEntity(kind)
    const look = player.lookAngle
    mob.setPosition(player.x + look.x() * 6, player.y, player.z + look.z() * 6)
    mob.finalizeSpawn(player.level, player.level.getCurrentDifficultyAt(player.blockPosition()), 'command', null, null)
    mob.spawn()
    ctx.source.server.scheduleInTicks(5, () => makeElite(mob, act, powers || rollElitePowers(act, ELITE_ACTS[act].powers), 1))
    return 1
  }
  const act = ctx => A.INTEGER.getResult(ctx, 'act')
  event.register(C.literal('elite').requires(s => s.hasPermission(2)).executes(ctx => spawn(ctx, eliteAct(ctx.source.playerOrException), 'minecraft:zombie', null))
    .then(C.argument('act', Java.loadClass('com.mojang.brigadier.arguments.IntegerArgumentType').integer(1, 6)).executes(ctx => spawn(ctx, act(ctx), 'minecraft:zombie', null))
      .then(C.argument('monster', A.RESOURCE_LOCATION.create(event)).executes(ctx => spawn(ctx, act(ctx), String(A.RESOURCE_LOCATION.getResult(ctx, 'monster')), null))
        .then(C.argument('powers', A.GREEDY_STRING.create(event)).executes(ctx => spawn(ctx, act(ctx), String(A.RESOURCE_LOCATION.getResult(ctx, 'monster')), String(A.GREEDY_STRING.getResult(ctx, 'powers')).split(',')))))))
})

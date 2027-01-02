// Your fruit is your class. Draw five at an altar and eat one (that runs /fruit choose), earn more moves by beating act bosses.
const FRUITS = {
  nowy: { name: 'Nowy, frost', moves: 7, weapon: 'spmovesets:lanza_glacial' },
  pyro: { name: 'Pyro, fire', moves: 7, weapon: 'spmovesets:colmillo_salamandra' },
  lectro: { name: 'Lectro, lightning', moves: 6, weapon: 'spmovesets:baston_tesla' },
  nebu: { name: 'Nebu, mist', moves: 6, weapon: 'spmovesets:katana_niebla' },
  zyra: { name: 'Zyra, brawler', moves: 6, weapon: 'spmovesets:pulseras_choque' },
  atsu: { name: 'Atsu, gravity', moves: 6, weapon: 'spmovesets:mazo_gravitatorio' },
  ope: { name: 'Ope, space surgeon', moves: 7, weapon: 'spmovesets:nodachi_cirujano' },
  sonna: { name: 'Sonna, rhythm blades', moves: 7, weapon: 'spmovesets:cuchillas_festival' },
  nita: { name: 'Nita, stars', moves: 7, weapon: 'spmovesets:aro_zodiacal' },
  vita: { name: 'Vita, nature summoner', moves: 6, weapon: 'spmovesets:baculo_arbol' },
  fryda: { name: 'Fryda, film speedster', moves: 6, weapon: 'spmovesets:estoque_celuloide' },
  goddy: { name: 'Goddy, light spears', moves: 7, weapon: 'spmovesets:lanza_serafin' },
  darky: { name: 'Darky, shadow summoner', moves: 7, weapon: 'spmovesets:guadana_heraldo' },
}
// What the beaten bosses are worth (moves, awakenings, the next rune) is worked out in our jar, which shows it in the handbook too
const Growth = Java.loadClass('oathfall.fruits.Growth')

function fruitBosses(player) {
  const list = String(player.persistentData.getString('fruit_bosses'))
  return list ? list.split(' ') : []
}
// Names the moves from this one on and says how to use them (the same lines as the one above the hotbar)
function tellMoves(player, fruit, from) {
  for (let i = from; i <= Growth.moves(player); i++) player.tell(Text.yellow(i + ' ').append(Text.translate('oathfall_fruits.hint.' + fruit + '.' + i).white()))
  player.tell(Text.gray('To read all about a move, press K and point at it in your fruit tree.'))
}
// Takes away every fruit and gives back the chosen one with the moves earned
function fruitApply(player) {
  const run = c => player.server.runCommandSilent(c)
  const who = player.username
  const fruit = String(player.persistentData.getString('fruit'))
  const moves = FRUITS[fruit] ? Growth.moves(player) : 0
  // Only what is not earned is taken away: giving a move back would announce it again.
  Object.keys(FRUITS).forEach(f => {
    const kept = f == fruit ? moves : 0
    if (f != fruit) run('advancement revoke ' + who + ' only spmovesets:' + f)
    for (let i = kept + 1; i <= 7; i++) run('advancement revoke ' + who + ' only spmovesets:' + f + '_ab' + i)
  })
  if (!FRUITS[fruit]) return
  run('advancement grant ' + who + ' only spmovesets:' + fruit)
  for (let i = 1; i <= moves; i++) run('advancement grant ' + who + ' only spmovesets:' + fruit + '_ab' + i)
  run('advancement grant ' + who + ' only oathfall:fruit_chosen')
  const armed = String(player.persistentData.getString('fruit_weapon')).split(' ')
  if (moves >= FRUITS[fruit].moves && armed.indexOf(fruit) < 0) {
    player.persistentData.putString('fruit_weapon', armed.concat(fruit).join(' ').trim())
    player.give(FRUITS[fruit].weapon)
    player.tell(Text.gold('Your fruit is complete. Its weapon is yours.'))
  }
  // The energy level is raised by meditating and stays when the fruit changes. A first fruit starts at 1.
  run('advancement grant ' + who + ' only spmovesets:energylvl1')
}
const SkillsAPI = Java.loadClass('net.puffish.skillsmod.api.SkillsAPI')
const MASTERY_SHAPE = 4   // raise it when mastery.py or fruit_trees.py gets another shape: everyone gets their points back and is told so
function newMastery(player) {
  const data = player.persistentData
  const had = data.getInt('mastery_shape')
  if (had == MASTERY_SHAPE) return
  data.putInt('mastery_shape', MASTERY_SHAPE)
  const mastery = SkillsAPI.getCategory('skill_tree_rpgs:weapon_skills').get()
  if (had < 3) mastery.resetSkills(player)   // Weapon and Body is the same since 3
  Object.keys(FRUITS).forEach(f => SkillsAPI.getCategory('oathfall_fruits:' + f).get().resetSkills(player))
  const points = mastery.getPointsTotal(player) - mastery.getPoints(player, 'oathfall_fruits:share')
  if (points > 0) player.tell(Text.gold('Your fruit has one tree now: its moves, and what makes them stronger. You have the points of your fruit back' + (had < 3 ? ', and those of Weapon and Body too' : '') + '. Press K to spend them.'))
}
const START_KEYS = 5   // one key draws one fruit, and the altar never repeats one you carry

PlayerEvents.loggedIn(event => {
  const player = event.player, data = player.persistentData
  newMastery(player)
  if (String(data.getString('fruit'))) return fruitApply(player)   // brings a fruit chosen in an earlier version up to date
  if (!data.getBoolean('altar_keys')) {
    data.putBoolean('altar_keys', true)
    player.give(Item.of('spmovesets:gacha_fruta_key', START_KEYS))
  }
  player.tell(Text.gold('Choose your fruit. Right click the altar in the village shrine with a key: each key gives a different fruit. Then eat the one you want, and keep the others to change later.'))
})

// Until you have a fruit, a line above the hotbar points to the altar of the starting village
PlayerEvents.tick(event => {
  const player = event.player
  if (player.age % 20 != 0 || String(player.persistentData.getString('fruit'))) return
  const altar = player.server.persistentData.getIntArray('start_altar')
  if (altar.length < 3 || String(player.level.dimension) != 'minecraft:overworld') return
  const dx = altar[0] - player.x, dz = altar[2] - player.z, far = Math.round(Math.sqrt(dx * dx + dz * dz))
  if (far < 8) return
  // plain comparisons: picking from a list by a computed number gives the wrong entry in KubeJS
  const ns = dz < -0.38 * far ? 'north' : dz > 0.38 * far ? 'south' : '', ew = dx < -0.38 * far ? 'west' : dx > 0.38 * far ? 'east' : ''
  const way = ns + (ns && ew ? '-' : '') + ew
  player.setStatusMessage(Text.gold('Your fruit waits at the altar: ' + far + ' blocks ' + way))
})

// The first win over a fruit boss gives a rune the player never had. After all of them it gives altar keys.
function giveRune(player) {
  const rune = String(Growth.nextRune(player))
  if (!rune) return player.give(Item.of('spmovesets:gacha_fruta_key', 2))
  const data = player.persistentData
  data.putString('fruit_runes', (String(data.getString('fruit_runes')) + ' ' + rune).trim())
  player.give('spmovesets:artefacto_' + rune)
}

EntityEvents.death(event => {
  const id = String(event.entity.type)
  if (!Growth.counts(id)) return
  event.server.players.filter(p => p.level.dimension == event.entity.level.dimension && p.distanceToEntitySqr(event.entity) < 4096).forEach(p => {
    const beaten = fruitBosses(p)
    if (beaten.indexOf(id) >= 0) return
    const chosen = !!FRUITS[String(p.persistentData.getString('fruit'))]
    const moves = Growth.moves(p), awake = Growth.awakenings(p), points = Growth.points(p)
    beaten.push(id)
    p.persistentData.putString('fruit_bosses', beaten.join(' '))
    if (Growth.isFruitBoss(id)) giveRune(p)
    if (!chosen) return
    if (Growth.moves(p) > moves) {
      fruitApply(p)
      p.tell(Text.gold(Growth.moves(p) > moves + 1 ? 'Your fruit grows stronger. You have new moves:' : 'Your fruit grows stronger. You have a new move:'))
      tellMoves(p, String(p.persistentData.getString('fruit')), moves + 1)
    }
    if (Growth.points(p) > points) p.tell(Text.gold('Your fruit tree has one more point. Press K to spend it.'))
    if (Growth.awakenings(p) > awake) p.tell(Text.gold('Your fruit awakens: ').append(Text.translate(Growth.latest(p)).yellow()).append(Text.gold(' comes back sooner, and all your moves hit harder.')))
  })
})

ServerEvents.commandRegistry(event => {
  const C = event.commands, A = event.arguments
  event.register(C.literal('fruit')
    .then(C.literal('choose').then(C.argument('fruit', A.WORD.create(event)).executes(ctx => {
      const player = ctx.source.playerOrException
      const fruit = String(A.WORD.getResult(ctx, 'fruit'))
      if (!FRUITS[fruit]) return 0
      const old = String(player.persistentData.getString('fruit'))
      if (old && !ctx.source.hasPermission(2)) { player.tell('You already have a fruit. An operator can change it.'); return 0 }
      player.persistentData.putString('fruit', fruit)
      fruitApply(player)
      player.tell(Text.gold('You are now ' + FRUITS[fruit].name + '. 1 to ' + Growth.moves(player) + ' are your moves, and the mouse wheel changes what you hold. Hold R to charge energy, Z locks on to an enemy, X switches the fruit off and on.'))
      tellMoves(player, fruit, 1)
      return 1
    })))
    // for testing: /fruit awaken 12 gives that many awakenings; /fruit awaken 0 goes back to what you earned
    .then(C.literal('awaken').requires(s => s.hasPermission(2)).then(C.argument('count', A.INTEGER.create(event)).executes(ctx => {
      ctx.source.playerOrException.persistentData.putInt('fruit_awaken_test', Math.max(0, A.INTEGER.getResult(ctx, 'count')))
      return 1
    })))
    // for testing: /fruit moves 7 gives that many moves; /fruit moves 0 goes back to what you earned
    .then(C.literal('moves').requires(s => s.hasPermission(2)).then(C.argument('count', A.INTEGER.create(event)).executes(ctx => {
      const player = ctx.source.playerOrException
      player.persistentData.putInt('fruit_test', Math.max(0, A.INTEGER.getResult(ctx, 'count')))
      fruitApply(player)
      return 1
    }))))
})

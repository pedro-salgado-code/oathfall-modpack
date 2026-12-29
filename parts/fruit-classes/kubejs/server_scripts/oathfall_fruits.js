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
const FRUIT_BOSSES = ["spmovesets:mimo", "spmovesets:bufon_pirotecnico", "spmovesets:ent_ancestral", "spmovesets:ciervo_glacial", "spmovesets:mantis_orquidea", "spmovesets:pangolin_sismico", "spmovesets:coloso_magma", "spmovesets:salamandra_reina", "spmovesets:dragon_tormenta", "spmovesets:oni_taiko", "spmovesets:ronin_bruma", "spmovesets:kitsune_niebla", "spmovesets:rey_liche", "spmovesets:cubo_vacio", "spmovesets:custodio_inmovil", "spmovesets:monje_vacio", "spmovesets:asura_choque", "spmovesets:dama_ventisca", "spmovesets:ofanim", "spmovesets:serafin_caido", "spmovesets:leviatan", "spmovesets:tejedora_estrellas"]
// Fruit artifacts only drop in the mod's Survival world mode. Here the first win over each fruit boss gives one.
const ARTIFACTS = ['hyper_charge', 'blood_pact', 'last_reserve', 'catalyst', 'idle_recovery', 'elemental_leech', 'primed_edge', 'double_edge', 'double_echo', 'broken_bond', 'stone_skin', 'second_wind', 'false_step']
const START_MOVES = 2        // moves you have on choosing
const BOSSES_PER_MOVE = 2    // different act bosses for each further move, so all are yours around the end of Act 2
const ACT_BOSSES = ["mowziesmobs:umvuthi", "mowziesmobs:frostmaw", "cataclysm:amethyst_crab", "legendary_monsters:mossy_golem", "legendary_monsters:overgrown_colossus", "mowziesmobs:ferrous_wroughtnaut", "mowziesmobs:sculptor", "legendary_monsters:dune_sentinel", "legendary_monsters:frostbitten_golem", "legendary_monsters:cloud_golem", "block_factorys_bosses:yeti", "block_factorys_bosses:sandworm", "monsterexpansion:ignathos", "cataclysm:coralssus", "block_factorys_bosses:infernal_dragon", "threateningly_mobs:ferox_death_worm", "legendary_monsters:lava_eater", "legendary_monsters:skeletosaurus", "legendary_monsters:warped_fungussus", "legendary_monsters:withered_abomination", "netherman:gilded_golem", "aether:slider", "aether:valkyrie_queen", "aether:sun_spirit", "minecraft:wither", "cataclysm:wadjet", "block_factorys_bosses:underworld_knight", "legendary_monsters:beheaded_knight", "legendary_monsters:resurrected_knight", "legendary_monsters:posessed_paladin", "legendary_monsters:ancient_guardian", "block_factorys_bosses:kraken", "monsterexpansion:skrythe", "monsterexpansion:rakoth", "eeeabsmobs:nameless_guardian", "eeeabsmobs:relic_annihilator", "eeeabsmobs:immortal", "cataclysm:aptrgangr", "deeperdarker:stalker", "minecraft:warden", "ydtwo:twisted_warden", "threateningly_mobs:terra_dragon_re", "threateningly_mobs:the_inferno", "threateningly_mobs:ferox_iceworm", "minecraft:ender_dragon", "legendary_monsters:shulker_mimic", "legendary_monsters:endersent", "legendary_monsters:annihilation_pursuer", "monsterexpansion:rhyza", "monsterexpansion:leivekilth", "cataclysm:ender_golem", "cataclysm:the_harbinger", "cataclysm:netherite_monstrosity", "eeeabsmobs:realm_warden", "cataclysm:ender_guardian", "threateningly_mobs:titan_rabbit_re", "threateningly_mobs:abyss_fang", "cataclysm:the_prowler", "cataclysm:kobolediator", "cataclysm:clawdian", "netherman:bell_guardian", "cataclysm:ancient_remnant", "cataclysm:maledictus", "cataclysm:the_leviathan", "cataclysm:scylla", "legendary_monsters:the_obliterator", "netherman:azazel", "netherman:azazel_human", "cataclysm:ignis", "threateningly_mobs:corrupted_heroicsoul", "threateningly_mobs:hypocritical_saint"]

function fruitBosses(player) {
  const list = String(player.persistentData.getString('fruit_bosses'))
  return list ? list.split(' ') : []
}
function fruitMoves(player, fruit) {
  const test = player.persistentData.getInt('fruit_test')
  return Math.min(FRUITS[fruit].moves, test || START_MOVES + Math.floor(fruitBosses(player).length / BOSSES_PER_MOVE))
}
// Names the moves from this one on and says how to use them (the same lines as the one above the hotbar)
function tellMoves(player, fruit, from) {
  for (let i = from; i <= fruitMoves(player, fruit); i++) player.tell(Text.yellow(i + ' ').append(Text.translate('oathfall_fruits.hint.' + fruit + '.' + i).white()))
  player.tell(Text.gray('To read all about a move, press U, open Abilities and point at it.'))
}
// Takes away every fruit and gives back the chosen one with the moves earned
function fruitApply(player) {
  const run = c => player.server.runCommandSilent(c)
  const who = player.username
  const fruit = String(player.persistentData.getString('fruit'))
  Object.keys(FRUITS).forEach(f => {
    run('advancement revoke ' + who + ' only spmovesets:' + f)
    for (let i = 1; i <= 7; i++) run('advancement revoke ' + who + ' only spmovesets:' + f + '_ab' + i)
  })
  if (!FRUITS[fruit]) return
  const moves = fruitMoves(player, fruit)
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
const START_KEYS = 5   // one key draws one fruit, and the altar never repeats one you carry

PlayerEvents.loggedIn(event => {
  const player = event.player, data = player.persistentData
  if (String(data.getString('fruit'))) return fruitApply(player)   // brings a fruit chosen in an earlier version up to date
  if (!data.getBoolean('altar_keys')) {
    data.putBoolean('altar_keys', true)
    player.give(Item.of('spmovesets:gacha_fruta_key', START_KEYS))
  }
  player.tell(Text.gold('Choose your fruit. Right click the altar in the village shrine with a key: each key gives a different fruit. Then eat the one you want. The others wither.'))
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

EntityEvents.death(event => {
  const id = String(event.entity.type)
  if (ACT_BOSSES.indexOf(id) < 0 && FRUIT_BOSSES.indexOf(id) < 0) return
  event.server.players.filter(p => p.level.dimension == event.entity.level.dimension && p.distanceToEntitySqr(event.entity) < 4096).forEach(p => {
    const fruit = String(p.persistentData.getString('fruit'))
    const beaten = fruitBosses(p)
    if (beaten.indexOf(id) >= 0) return
    const before = FRUITS[fruit] ? fruitMoves(p, fruit) : 0
    beaten.push(id)
    p.persistentData.putString('fruit_bosses', beaten.join(' '))
    if (FRUIT_BOSSES.indexOf(id) >= 0) p.give('spmovesets:artefacto_' + ARTIFACTS[Math.floor(Math.random() * ARTIFACTS.length)])
    if (FRUITS[fruit] && fruitMoves(p, fruit) > before) {
      fruitApply(p)
      p.tell(Text.gold('Your fruit grows stronger. You have a new move:'))
      tellMoves(p, fruit, before + 1)
    }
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
      player.tell(Text.gold('You are now ' + FRUITS[fruit].name + '. 1 to ' + fruitMoves(player, fruit) + ' are your moves, and the mouse wheel changes what you hold. Hold R to charge energy, Z locks on to an enemy, X switches the fruit off and on.'))
      tellMoves(player, fruit, 1)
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

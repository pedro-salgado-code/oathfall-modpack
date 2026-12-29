// Written by parts/fruit-classes/gear/gen.py: late bosses can give a Fruit Heart, which is cut into fruit gear at a stonecutter.
// Each player nearby has their own chance: this much on the first win over a boss, 0.05 on every later one.
const HEART_CHANCE = {"minecraft:ender_dragon": 0.15, "legendary_monsters:shulker_mimic": 0.15, "legendary_monsters:endersent": 0.15, "legendary_monsters:annihilation_pursuer": 0.15, "monsterexpansion:rhyza": 0.15, "monsterexpansion:leivekilth": 0.15, "cataclysm:ender_golem": 0.15, "cataclysm:the_harbinger": 0.15, "cataclysm:netherite_monstrosity": 0.15, "eeeabsmobs:realm_warden": 0.15, "cataclysm:ender_guardian": 0.15, "threateningly_mobs:titan_rabbit_re": 0.15, "threateningly_mobs:abyss_fang": 0.15, "cataclysm:the_prowler": 0.15, "cataclysm:kobolediator": 0.15, "cataclysm:clawdian": 0.15, "netherman:bell_guardian": 0.15, "spmovesets:rey_liche": 0.15, "spmovesets:cubo_vacio": 0.15, "spmovesets:custodio_inmovil": 0.15, "spmovesets:monje_vacio": 0.15, "cataclysm:ancient_remnant": 0.35, "cataclysm:maledictus": 0.35, "cataclysm:the_leviathan": 0.35, "cataclysm:scylla": 0.35, "legendary_monsters:the_obliterator": 0.35, "netherman:azazel_human": 0.35, "cataclysm:ignis": 0.35, "threateningly_mobs:corrupted_heroicsoul": 0.35, "spmovesets:asura_choque": 0.35, "spmovesets:dama_ventisca": 0.35, "spmovesets:ofanim": 0.35, "spmovesets:serafin_caido": 0.35, "spmovesets:leviatan": 0.35, "spmovesets:tejedora_estrellas": 0.35}
EntityEvents.death(event => {
  const id = String(event.entity.type), first = HEART_CHANCE[id]
  if (!first) return
  event.server.players.filter(p => p.level.dimension == event.entity.level.dimension && p.distanceToEntitySqr(event.entity) < 4096).forEach(p => {
    const data = p.persistentData, list = String(data.getString('heart_bosses')), beaten = list ? list.split(' ') : []
    const isNew = beaten.indexOf(id) < 0
    if (isNew) data.putString('heart_bosses', beaten.concat(id).join(' '))
    if (Math.random() >= (isNew ? first : 0.05)) return
    p.give('oathfall_fruits:fruit_heart')
    p.tell(Text.gold('You found a Fruit Heart. Cut it at a stonecutter into fruit gear of your choice.'))
  })
})

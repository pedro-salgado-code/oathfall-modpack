// Proof of concept: your class weapon gives you one SPMovesets moveset. No fruits, gacha or shrines.
const MOVESETS = [
  { fruit: 'nowy', test: id => id.startsWith('elemental_wizards_rpg:') && id.includes('aqua') },              // water mage -> frost
  { fruit: 'atsu', test: id => id.startsWith('elemental_wizards_rpg:') && id.includes('terra') },             // earth mage -> gravity
  { fruit: 'zyra', test: id => /^(rogues|paladins|arsenal):.*(double_axe|glaive|claymore|great_hammer)/.test(id) } // warrior -> impact
]
PlayerEvents.tick(event => {
  const player = event.player
  if (player.age % 10 !== 0) return
  const match = MOVESETS.find(m => m.test(String(player.mainHandItem.id)))
  if (!match) return   // other items (food, pickaxe) keep the moveset you had
  const data = player.persistentData
  const old = String(data.getString('poc_moveset'))
  if (old === match.fruit) return
  const run = c => event.server.runCommandSilent(c)
  const name = player.username
  const all = (verb, fruit) => {
    run(`advancement ${verb} ${name} only spmovesets:${fruit}`)
    for (let i = 1; i <= 7; i++) run(`advancement ${verb} ${name} only spmovesets:${fruit}_ab${i}`)
  }
  if (old) all('revoke', old)
  all('grant', match.fruit)
  for (let i = 1; i <= 3; i++) run(`advancement grant ${name} only spmovesets:energylvl${i}`)
  data.putString('poc_moveset', match.fruit)
  player.tell(`Your weapon gave you the ${match.fruit} moveset. Press X to switch it on.`)
})

// Both forms of Azazel finish their own death scene and vanish with 1 health, so the game never sees them die.
// If the player gives up the weapon, Azazel vanishes with more health than that, and it must not count.
// Uses the quest_credit command from quest_boss_credit.js.
const AZAZEL_FORMS = ['netherman:azazel', 'netherman:azazel_human']
let livingAzazels = []

EntityEvents.spawned(event => {
  if (AZAZEL_FORMS.includes(String(event.entity.type))) livingAzazels.push(event.entity)
})

function creditAzazel(server, boss) {
  let near = server.players.filter(p => p.level.dimension == boss.level.dimension && p.distanceToEntitySqr(boss) < 4096)
  if (near.length > 0) server.runCommandSilent(`execute as ${near[0].username} at @s run quest_credit ${boss.type}`)
}

ServerEvents.tick(event => {
  if (livingAzazels.length == 0) return
  let gone = livingAzazels.filter(boss => boss.removed)
  if (gone.length == 0) return
  livingAzazels = livingAzazels.filter(boss => !boss.removed)
  gone.filter(boss => String(boss.removalReason) == 'DISCARDED' && boss.health <= 1).forEach(boss => creditAzazel(event.server, boss))
})

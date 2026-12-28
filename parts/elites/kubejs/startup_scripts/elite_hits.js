// The part of the elites (server_scripts/elites.js) that changes hits, which only a startup script can do.
// An elite carries oathfall_elite = { hit: damage before armor, powers: 'swift,frost' }.
const EliteEffects = Java.loadClass('net.minecraft.world.effect.MobEffects')
const EliteEffect = Java.loadClass('net.minecraft.world.effect.MobEffectInstance')
const ElitePlayer = Java.loadClass('net.minecraft.world.entity.player.Player')

function eliteOf(entity) {
  return entity != null && entity.getPersistentData().contains('oathfall_elite') ? entity.getPersistentData().getCompound('oathfall_elite') : null
}

function eliteHit(event) {
  const victim = event.getEntity()
  const hurt = eliteOf(victim)
  if (hurt != null && String(hurt.getString('powers')).includes('stone') && victim.getHealth() > victim.getMaxHealth() / 2) event.setAmount(event.getAmount() * 0.5)

  if (!(victim instanceof ElitePlayer)) return
  const attacker = event.getSource().actual
  const elite = eliteOf(attacker)
  if (elite == null) return
  const hit = elite.getFloat('hit'), powers = String(elite.getString('powers'))
  event.setAmount(Math.min(Math.max(event.getAmount(), hit), hit * 1.25))
  if (powers.includes('vampire')) attacker.heal(attacker.getMaxHealth() * 0.08)
  if (powers.includes('frost')) victim.addEffect(new EliteEffect(EliteEffects.MOVEMENT_SLOWDOWN, 40, 1))
  if (powers.includes('venom')) victim.addEffect(new EliteEffect(EliteEffects.POISON, 80, 0))
  if (powers.includes('fire')) victim.setSecondsOnFire(4)
}

// An error in here would stop the whole game, so it only goes to the log.
ForgeEvents.onEvent('net.minecraftforge.event.entity.living.LivingHurtEvent', event => {
  try { eliteHit(event) } catch (err) { console.error('elite hit: ' + err) }
})

// A zombie that drowns would turn into a normal monster that still has the elite's name.
ForgeEvents.onEvent('net.minecraftforge.event.entity.living.LivingConversionEvent$Pre', event => {
  if (eliteOf(event.getEntity()) != null) event.setCanceled(true)
})

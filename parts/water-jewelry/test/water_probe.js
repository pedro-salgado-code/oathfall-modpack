// Test tool, never ship it. "wp power" tells Ann's spell power by school, "wp tables" the shop and mission rewards with water items.
const WP = {
  Power: Java.loadClass('net.spell_power.api.SpellPower'), Schools: Java.loadClass('net.spell_power.api.SpellSchools')
}
ServerEvents.commandRegistry(event => {
  const C = event.commands
  event.register(C.literal('wp').then(C.literal('power').executes(c => {
    const p = c.source.server.playerList.players.get(0), out = {}
    ;['water', 'air', 'earth', 'nature', 'fire'].forEach(s => {
      const r = WP.Power.getSpellPower(WP.Schools.getSchool('spell_power:' + s), p)
      out[s] = [r.baseValue(), r.criticalChance(), r.criticalDamage(), WP.Power.getHaste(p, WP.Schools.getSchool('spell_power:' + s))].map(v => Math.round(v * 1000) / 1000)
    })
    JsonIO.write('kubejs/wp.json', out); return 1
  })).then(C.literal('tables').executes(c => {
    const out = {}
    Java.loadClass('dev.ftb.mods.ftbquests.quest.ServerQuestFile').INSTANCE.getRewardTables().forEach(t => {
      t.getWeightedRewards().forEach(w => { const r = w.getReward(); if (r.getItem) { const s = String(r.getItem()); if (/aquamarine|peridot|_(water|air|earth|nature)_/.test(s)) (out[String(t.getRawTitle())] = out[String(t.getRawTitle())] || []).push(s) } })
    })
    JsonIO.write('kubejs/wp.json', out); return 1
  })))
})

// Test probe, never shipped. /ep attack <tag>, /ep watch <ticks>, /ep items, /ep rolls
const EPReg = Java.loadClass('net.minecraft.core.registries.BuiltInRegistries')
const EPRL = Java.loadClass('net.minecraft.resources.ResourceLocation')
const EPInt = Java.loadClass('com.mojang.brigadier.arguments.IntegerArgumentType')
const EPStr = Java.loadClass('com.mojang.brigadier.arguments.StringArgumentType')
const EPHelper = Java.loadClass('net.minecraft.world.item.enchantment.EnchantmentHelper')
const EPParams = Java.loadClass('net.minecraft.world.level.storage.loot.LootParams$Builder')
const EPSets = Java.loadClass('net.minecraft.world.level.storage.loot.parameters.LootContextParamSets')
const EPParam = Java.loadClass('net.minecraft.world.level.storage.loot.parameters.LootContextParams')
let epUntil = 0, epStart = 0, epSeen = {}, epLog = [], epQueue = []

function epTagged(level) {
  const out = {}
  level.getEntities().forEach(e => { if (e.isLiving()) e.tags.forEach(t => { if (String(t).startsWith('e_')) out[String(t)] = e }) })
  return out
}
function epItems() {

      let itemsOut = { fits: {}, weaponsWithout: [], table: [] }
      let ours = []
      EPReg.ENCHANTMENT.forEach(e => { if (String(EPReg.ENCHANTMENT.getKey(e)).startsWith('oathfall_enchants')) ours.push(e) })
      EPReg.ITEM.keySet().forEach(i => {
        let stack = Item.of(String(i))
        let can = ours.filter(e => e.canEnchant(stack)).map(e => String(EPReg.ENCHANTMENT.getKey(e)).split(':')[1])
        let id = String(i)
        itemsOut.fits[can.join(',')] = (itemsOut.fits[can.join(',')] || []).concat([id])
      })
      let itemsRandom = Java.loadClass('net.minecraft.util.RandomSource').create()
      ;['minecraft:diamond_sword', 'minecraft:book', 'minecraft:bow'].forEach(n => {
        for (let k = 0; k < 300; k++) EPHelper.selectEnchantment(itemsRandom, Item.of(n), 30, true).forEach(x => { let id = String(EPReg.ENCHANTMENT.getKey(x.enchantment)); if (id.startsWith('oathfall_en')) itemsOut.table.push(id) })
      })
      itemsOut.pairs = ours.map(a => ours.filter(b => a.isCompatibleWith(b)).length)
      JsonIO.write('kubejs/ep-items.json', itemsOut); }
function epRolls(ctx) {

      let s = ctx.source.server, p = s.players[0], q = JsonIO.read('kubejs/ep-tables.json'), rollsOut = {}
      let z = p.level.createEntity('minecraft:zombie')
      q.tables.forEach(t => {
        let got = {}, table = s.getLootData().getLootTable(new EPRL(t)), boss = String(t).includes('entities/')
        let until = Date.now() + 700
        got.rolls = 0
        for (let k = 0; k < EPInt.getInteger(ctx, 'n') && Date.now() < until; k++) {
          got.rolls++
          let b = new EPParams(p.level).withParameter(EPParam.ORIGIN, p.position())
          if (boss) b = b.withParameter(EPParam.THIS_ENTITY, z).withParameter(EPParam.DAMAGE_SOURCE, p.level.damageSources().playerAttack(p)).withParameter(EPParam.KILLER_ENTITY, p).withParameter(EPParam.LAST_DAMAGE_PLAYER, p)
          table.getRandomItems(b.create(boss ? EPSets.ENTITY : EPSets.CHEST)).forEach(st => {
            let m = String(st.nbt).match(/oathfall_enchants:(\w+)/g)
            if (m) m.forEach(x => { let key = String(st.id).split(':')[1] + ' ' + x.split(':')[1]; got[key] = (got[key] || 0) + 1 })
          })
        }
        rollsOut[t] = got
      })
      JsonIO.write('kubejs/ep-rolls.json', rollsOut); }
function epAnvil(ctx) {
  let p = ctx.source.server.players[0], out = []
  let Menu = Java.loadClass('net.minecraft.world.inventory.AnvilMenu'), Access = Java.loadClass('net.minecraft.world.inventory.ContainerLevelAccess')
  let book = n => Item.of('minecraft:enchanted_book', `{StoredEnchantments:[{id:"oathfall_enchants:${n}",lvl:1s}]}`)
  let tries = [['minecraft:diamond_sword', '', 'chain_lightning'], ['minecraft:diamond_sword', '{Enchantments:[{id:"oathfall_enchants:chain_lightning",lvl:1s}]}', 'frostbite'], ['wizards:staff_fire', '', 'lifesteal'], ['minecraft:bow', '{Enchantments:[{id:"minecraft:power",lvl:4s}]}', 'maelstrom'], ['minecraft:diamond_boots', '', 'ember_step'], ['minecraft:diamond_boots', '', 'last_stand'], ['minecraft:diamond_pickaxe', '', 'frostbite']]
  tries.forEach(t => {
    let m = new Menu(99, p.inventory, Access.create(p.level, p.blockPosition()))
    m.getSlot(0).set(t[1] ? Item.of(t[0], t[1]) : Item.of(t[0])); m.getSlot(1).set(book(t[2]))
    let r = m.getSlot(2).getItem()
    out.push(`${t[0]} ${t[1]} + ${t[2]} = ${r.isEmpty() ? 'refused' : String(r.nbt) + ' cost ' + m.getCost()}`)
  })
  let two = new Menu(99, p.inventory, Access.create(p.level, p.blockPosition()))
  two.getSlot(0).set(book('chain_lightning')); two.getSlot(1).set(book('chain_lightning'))
  out.push('two equal books = ' + String(two.getSlot(2).getItem().nbt))
  JsonIO.write('kubejs/ep-anvil.json', { out: out })
}
ServerEvents.tick(event => {
  const s = event.server
  if (epQueue.length) { let next = epQueue.filter(q => q.at <= s.tickCount); epQueue = epQueue.filter(q => q.at > s.tickCount); next.forEach(q => q.run()) }
  if (s.tickCount > epUntil) {
    if (epLog.length) { JsonIO.write('kubejs/ep.json', { log: epLog, done: true }); epLog = [] }
    return
  }
  const p = s.players[0], now = epTagged(p.level), t = s.tickCount - epStart
  now['player'] = p
  Object.keys(now).forEach(k => {
    let h = Math.round(now[k].health * 100) / 100
    if (epSeen[k] != null && epSeen[k] != h) epLog.push(`${t} ${k} ${epSeen[k]}->${h}`)
    epSeen[k] = h
  })
  Object.keys(epSeen).forEach(k => { if (now[k] == null && epSeen[k] != 'gone') { epLog.push(`${t} ${k} gone`); epSeen[k] = 'gone' } })
})
ServerEvents.commandRegistry(event => {
  const C = event.commands
  event.register(C.literal('ep').requires(s => s.hasPermission(2))
    .then(C.literal('watch').then(C.argument('n', EPInt.integer()).executes(ctx => {
      const s = ctx.source.server
      epStart = s.tickCount; epSeen = {}; epLog = ['0 start']; epUntil = s.tickCount + EPInt.getInteger(ctx, 'n'); return 1 })))
    // attack <tag> <times> <gap>: full-strength hits by the first player
    .then(C.literal('attack').then(C.argument('tag', EPStr.word()).then(C.argument('times', EPInt.integer()).then(C.argument('gap', EPInt.integer()).executes(ctx => {
      const s = ctx.source.server, p = s.players[0], tag = EPStr.getString(ctx, 'tag'), gap = EPInt.getInteger(ctx, 'gap')
      for (let i = 0; i < EPInt.getInteger(ctx, 'times'); i++) epQueue.push({ at: s.tickCount + 2 + i * gap, run: () => {
        let e = epTagged(p.level)[tag]
        if (e) { p.attack(e) }
      } })
      return 1 })))))
    .then(C.literal('anvil').executes(ctx => { try { epAnvil(ctx); return 1 } catch (err) { console.error('ep: ' + err); return 0 } }))
    .then(C.literal('items').executes(ctx => { try { epItems(); return 1 } catch (err) { console.error('ep: ' + err); return 0 } }))
    .then(C.literal('rolls').then(C.argument('n', EPInt.integer()).executes(ctx => { try { epRolls(ctx); return 1 } catch (err) { console.error('ep: ' + err); return 0 } }))))
})

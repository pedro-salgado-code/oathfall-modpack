// test probe: writes kubejs/gear-dump.json with every wearable or fightable item, its bonuses, recipes, and what each loot list gives
const GD = {
  Tags: Java.loadClass('net.minecraft.tags.ItemTags'),
  RL: Java.loadClass('net.minecraft.resources.ResourceLocation'), Reg: Java.loadClass('net.minecraft.core.registries.BuiltInRegistries'),
  Slot: Java.loadClass('net.minecraft.world.entity.EquipmentSlot'), Mob: Java.loadClass('net.minecraft.world.entity.Mob'),
  Helper: Java.loadClass('net.spell_engine.api.spell.container.SpellContainerHelper'), Data: Java.loadClass('net.minecraft.world.level.storage.loot.LootDataType'),
  Armor: Java.loadClass('net.minecraft.world.item.ArmorItem'), Shield: Java.loadClass('net.minecraft.world.item.ShieldItem'),
  Proj: Java.loadClass('net.minecraft.world.item.ProjectileWeaponItem'), Digger: Java.loadClass('net.minecraft.world.item.DiggerItem')
}
function gdTags() {
  const out = {}
  JsonIO.readJson('kubejs/tagnames.json').forEach(e => {
    const name = String(e.getAsString()); let l = []
    GD.Reg.ITEM.getTagOrEmpty(GD.Tags.create(new GD.RL(name))).forEach(h => l.push(String(h.unwrapKey().get().location())))
    if (l.length) out[name] = l
  })
  return out
}
function gdItems() {
  const out = {}
  GD.Reg.ITEM.forEach(i => {
    const id = String(GD.Reg.ITEM.getKey(i)), s = i.getDefaultInstance(), r = { slots: {}, tags: [], spells: [] }
    var n = 0
    ;['mainhand', 'offhand', 'head', 'chest', 'legs', 'feet'].forEach(slot => {
      let got = []
      s.getAttributeModifiers(GD.Slot.byName(slot)).entries().forEach(e => {
        got.push([String(GD.Reg.ATTRIBUTE.getKey(e.getKey())), String(e.getValue().getOperation()), Number(e.getValue().getAmount())]); n++
      })
      if (got.length) r.slots[slot] = got
    })
    r.armor = i instanceof GD.Armor; r.shield = i instanceof GD.Shield; r.shoots = i instanceof GD.Proj; r.tool = i instanceof GD.Digger
    if (!n && !r.armor && !r.shield && !r.shoots) return
    r.equip = String(GD.Mob.getEquipmentSlotForItem(s).getName()); r.durability = Number(s.getMaxDamage()); r.cls = String(i.getClass().getName()); r.name = String(s.getHoverName().getString()); r.rarity = String(s.getRarity())
    try { let con = GD.Helper.containerFromItemStack(s); if (con) con.spell_ids().forEach(x => r.spells.push(String(x))) } catch (err) { r.spellError = String(err) }
    out[id] = r
  })
  return out
}
function gdIng(i) {
  var l = []
  i.getItemIds().forEach(s => { if (l.length < 60) l.push(String(s)) })
  return l
}
function gdOne(server, r, out) {
  var res = r.getResultItem(server.registryAccess()), ing = [], kind = String(r.getType())
  if (res == null || res.isEmpty()) return
  if (kind == 'smithing') ing = []
  else r.getIngredients().forEach(i => { var x = gdIng(i); if (x.length) ing.push(x) })
  out.push([String(res.id), String(r.getId()), kind, ing])
}
function gdRecipes(server) {
  const out = []
  server.getRecipeManager().getRecipes().forEach(r => { try { gdOne(server, r, out) } catch (e) { out.push(['error', String(r.getId()), String(e), []]) } })
  return out
}
ServerEvents.commandRegistry(event => {
  event.register(event.commands.literal('geardump').requires(s => s.hasPermission(2)).executes(ctx => {
    let a = null, tables = []; try {
      ctx.source.server.getLootData().getKeys(GD.Data.TABLE).forEach(k => tables.push(String(k)))
      a = { tags: gdTags(), items: gdItems(), recipes: gdRecipes(ctx.source.server), tables: tables }
    } catch (e) { a = { error: String(e) + ' ' + e.lineNumber } }
    JsonIO.write('kubejs/gear-dump.json', a); return 1
  }))
})

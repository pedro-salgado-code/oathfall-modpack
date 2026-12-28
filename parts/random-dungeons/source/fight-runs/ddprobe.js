const DDA = Java.loadClass('net.minecraft.world.entity.ai.attributes.Attributes')
const DDReg = Java.loadClass('net.minecraft.core.registries.BuiltInRegistries')
function ddLevel(server, id) { let f = null; server.getAllLevels().forEach(l => { if (String(l.dimension) == id) f = l }); return f }
ServerEvents.commandRegistry(event => {
  const C = event.commands
  event.register(C.literal('ddmobs').executes(ctx => {
    const level = ddLevel(ctx.source.server, 'minecraft:overworld'), out = {}
    DDReg.ENTITY_TYPE.keySet().forEach(id => {
      let ty, e, d
      try {
        ty = DDReg.ENTITY_TYPE.get(id)
        if (String(ty.getCategory()).toUpperCase() != 'MONSTER') return
        e = ty.create(level)
        if (!e || !e.getAttribute) return
        d = e.getAttribute(DDA.ATTACK_DAMAGE)
        out[String(id)] = [e.getMaxHealth(), d ? d.getValue() : 0, ty.getWidth(), ty.getHeight()]
        e.discard()
      } catch (x) { out['err '+String(id)] = String(x) }
    })
    JsonIO.write('kubejs/ddmobs.json', out); return 1
  }))
})

const DDPlace = Java.loadClass('com.catastrophe573.dimdungeons.structure.DungeonPlacement')
const DDGen = Java.loadClass('com.catastrophe573.dimdungeons.utils.DungeonGenData')
const DDType = Java.loadClass('com.catastrophe573.dimdungeons.structure.DungeonDesigner$DungeonType')
const DDData = Java.loadClass('com.catastrophe573.dimdungeons.dimension.DungeonData')
const DDSlot = Java.loadClass('net.minecraft.world.entity.EquipmentSlot')
const DDKinds = [['BASIC',0],['BASIC',0],['BASIC',0],['ADVANCED',0],['ADVANCED',0],['ADVANCED',0],['BASIC',1],['BASIC',2],['BASIC',3]]
ServerEvents.commandRegistry(event => {
  const C = event.commands
  // builds nine dungeons, the same call a key in a portal makes
  event.register(C.literal('ddbuild').executes(ctx => {
    const server = ctx.source.server, level = ddLevel(server, 'dimdungeons:dungeon_dimension')
    DDKinds.forEach((k, i) => {
      let g = DDGen.Create().setDungeonType(DDType.valueOf(k[0])).setTheme(k[1])
      let ok = DDPlace.beginDesignAndBuild(level, (60 + i) * 256, 0, g)
      ctx.source.sendSuccess(k + ' ' + ok, false)
    })
    return 1
  }))
  event.register(C.literal('ddstatus').executes(ctx => {
    const level = ddLevel(ctx.source.server, 'dimdungeons:dungeon_dimension')
    ctx.source.sendSuccess('more=' + DDData.get(level).hasMoreRoomsToBuild(), false); return 1
  }))
  // everything that lives in the dungeons right now
  event.register(C.literal('ddlist').executes(ctx => {
    const level = ddLevel(ctx.source.server, 'dimdungeons:dungeon_dimension'), out = []
    level.getAllEntities().forEach(e => {
      let live = e.isLiving && e.isLiving(), chest = live ? e.getItemBySlot(DDSlot.CHEST) : null
      out.push({ id: String(e.type), x: e.x, y: e.y, z: e.z, hp: live ? e.maxHealth : 0, item: e.item ? String(e.item.id) + ' ' + String(e.item.hoverName.string) : '',
        chest: chest && !chest.isEmpty() ? String(chest.id) + ' ' + String(chest.hoverName.string) : '' })
    })
    JsonIO.write('kubejs/ddlist.json', { list: out }); return 1
  }))
})
const DDStr = Java.loadClass('com.mojang.brigadier.arguments.StringArgumentType')
ServerEvents.commandRegistry(event => {
  const C = event.commands
  // ddmake "BASIC 0 80": one dungeon of a type and theme at an index
  event.register(C.literal('ddmake').then(C.argument('a', DDStr.greedyString()).executes(ctx => {
    const a = String(DDStr.getString(ctx, 'a')).split(' '), level = ddLevel(ctx.source.server, 'dimdungeons:dungeon_dimension')
    let g = DDGen.Create().setDungeonType(DDType.valueOf(a[0])).setTheme(parseInt(a[1]))
    ctx.source.sendSuccess(a + ' ' + DDPlace.beginDesignAndBuild(level, parseInt(a[2]) * 256, 0, g), false); return 1
  })))
})

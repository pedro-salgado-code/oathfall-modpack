// Test probes. Only ever copied into a test server, never shipped. The question is read from
// kubejs/verify-question.json, because a remote command may only have 1,460 letters. The answer goes to verify-answer.json.
const VMap = {
  Vec3: Java.loadClass('net.minecraft.world.phys.Vec3'),
  BlockPos: Java.loadClass('net.minecraft.core.BlockPos'),
  HolderSet: Java.loadClass('net.minecraft.core.HolderSet'),
  Registries: Java.loadClass('net.minecraft.core.registries.Registries'),
  ResourceKey: Java.loadClass('net.minecraft.resources.ResourceKey'),
  RL: Java.loadClass('net.minecraft.resources.ResourceLocation'),
  ArrayList: Java.loadClass('java.util.ArrayList'),
  LootParams: Java.loadClass('net.minecraft.world.level.storage.loot.LootParams$Builder'),
  Sets: Java.loadClass('net.minecraft.world.level.storage.loot.parameters.LootContextParamSets'),
  Params: Java.loadClass('net.minecraft.world.level.storage.loot.parameters.LootContextParams'),
  Slot: Java.loadClass('net.minecraft.world.entity.EquipmentSlot'),
  Status: Java.loadClass('net.minecraft.world.level.chunk.ChunkStatus'),
  Attributes: Java.loadClass('net.minecraft.world.entity.ai.attributes.Attributes'),
  LootTable: Java.loadClass('net.minecraft.world.level.storage.loot.LootTable'),
  Fake: Java.loadClass('net.minecraftforge.common.util.FakePlayerFactory'),
  Quests: Java.loadClass('dev.ftb.mods.ftbquests.quest.ServerQuestFile'),
  Quest: Java.loadClass('dev.ftb.mods.ftbquests.quest.Quest'),
  Revival: Java.loadClass('net.blay09.mods.hardcorerevival.api.HardcoreRevivalAPI'),
  Ticket: Java.loadClass('net.minecraft.server.level.TicketType'),
  Stats: Java.loadClass('net.minecraft.stats.Stats'),
  ChunkPos: Java.loadClass('net.minecraft.world.level.ChunkPos'),
  Unique: Java.loadClass('net.sweenus.simplyswords.item.UniqueSwordItem'),
  Registry: Java.loadClass('net.minecraft.core.registries.BuiltInRegistries')
}

function vLevel(server, dim) {
  let found = null
  server.getAllLevels().forEach(l => { if (String(l.dimension) == dim) found = l })
  if (found == null) throw new Error('no dimension ' + dim)
  return found
}

function vStructures(level, ids) {
  const registry = level.registryAccess().registryOrThrow(VMap.Registries.STRUCTURE)
  const list = new VMap.ArrayList()
  ids.forEach(id => {
    let h = registry.getHolder(VMap.ResourceKey.create(VMap.Registries.STRUCTURE, new VMap.RL(id)))
    if (h.isPresent()) list.add(h.get())
  })
  return list
}

const PROBES = {
  shaft: (server, q) => {
    const level = vLevel(server, 'minecraft:overworld')
    const list = vStructures(level, q.ids)
    const hit = level.getChunkSource().getGenerator().findNearestMapStructure(level, VMap.HolderSet.direct(list), new VMap.BlockPos(q.x, 64, q.z), 100, false)
    if (hit == null) return null
    const p = hit.getFirst()
    const chunk = level.getChunk(p.getX() >> 4, p.getZ() >> 4, VMap.Status.STRUCTURE_STARTS, true)
    const start = level.structureManager().getStartForStructure(null, hit.getSecond().value(), chunk)
    const pieces = []
    start.getPieces().forEach(e => { const b = e.getBoundingBox(); pieces.push([String(e.getClass().getSimpleName()), b.minX(), b.minY(), b.minZ(), b.maxX(), b.maxY(), b.maxZ()]) })
    return { id: String(hit.getSecond().unwrapKey().get().location()), x: p.getX(), z: p.getZ(), pieces: pieces }
  },
  force: (server, q) => {
    const level = vLevel(server, 'minecraft:overworld'), cs = level.getChunkSource()
    let done = 0
    q.chunks.forEach(c => {
      const at = new VMap.ChunkPos(c[0], c[1])
      if (q.first) cs.addRegionTicket(VMap.Ticket.FORCED, at, 1, at)
      if (q.last) cs.removeRegionTicket(VMap.Ticket.FORCED, at, 1, at)
      if (cs.getChunkNow(c[0], c[1]) != null) done++
    })
    return done
  },
  // nearest place of a kind, the way the compass and /locate find it
  find: (server, q) => {
    const level = vLevel(server, q.dim)
    const list = vStructures(level, q.ids)
    if (list.isEmpty()) return { missing: true }
    const hit = level.getChunkSource().getGenerator().findNearestMapStructure(level, VMap.HolderSet.direct(list), new VMap.BlockPos(q.x || 0, 64, q.z || 0), q.radius || 100, false)
    if (hit == null) return null
    const p = hit.getFirst()
    return { x: p.getX(), z: p.getZ(), id: String(hit.getSecond().unwrapKey().get().location()) }
  },
  // Is the place still written down in the world? This is the record the compass, visits and monsters depend on.
  record: (server, q) => {
    const level = vLevel(server, q.dim)
    const chunk = level.getChunk(q.x >> 4, q.z >> 4, VMap.Status.STRUCTURE_STARTS, true)
    const start = level.structureManager().getStartForStructure(null, vStructures(level, [q.id]).get(0).value(), chunk)
    return start != null && start.isValid()
  },
  // builds the land around places in the background; ask again until it says all are done
  build: (server, q) => {
    let done = 0
    q.places.forEach(p => {
      let level = vLevel(server, p.dim), at = new VMap.ChunkPos(p.x >> 4, p.z >> 4)
      if (q.first) level.getChunkSource().addRegionTicket(VMap.Ticket.FORCED, at, 2, at)
      if (q.last) level.getChunkSource().removeRegionTicket(VMap.Ticket.FORCED, at, 2, at)
      if (level.getChunkSource().getChunkNow(at.x, at.z) != null) done++
    })
    return done
  },
  // spawns each boss the normal way and reads its real strength
  bosses: (server, q) => {
    const level = vLevel(server, 'minecraft:overworld'), out = {}
    level.getChunk(0, 0)
    q.ids.forEach(id => {
      try {
        let e = VMap.Registry.ENTITY_TYPE.get(new VMap.RL(id)).create(level)
        e.setPos(new VMap.Vec3(8, 200, 8))
        level.addFreshEntity(e)
        let hit = e.getAttribute(VMap.Attributes.ATTACK_DAMAGE)
        out[id] = { health: e.getMaxHealth(), now: e.getHealth(), damage: hit == null ? null : hit.getValue() }
        e.discard()
      } catch (err) { out[id] = { error: String(err) } }
    })
    return out
  },
  // rolls chests and boss drops the way the game does and counts what comes out
  loot: (server, q) => {
    const level = vLevel(server, 'minecraft:overworld'), out = {}
    const victim = VMap.Registry.ENTITY_TYPE.get(new VMap.RL('minecraft:zombie')).create(level)
    const killer = VMap.Fake.getMinecraft(level)
    const where = new VMap.Vec3(8, 100, 8)
    q.tables.forEach(name => {
      const id = new VMap.RL(name)
      const table = server.getLootData().getLootTable(id)
      if (table == VMap.LootTable.EMPTY) { out[name] = { missing: 1 }; return }
      const got = {}
      const until = Date.now() + 1500   // chests with treasure maps search the world on every roll
      const boss = name.includes('entities/')
      for (let i = 0; i < q.rolls && (i < 5 || Date.now() < until); i++) {
        let b = new VMap.LootParams(level).withParameter(VMap.Params.ORIGIN, where)
        if (boss) b = b.withParameter(VMap.Params.THIS_ENTITY, victim).withParameter(VMap.Params.DAMAGE_SOURCE, level.damageSources().playerAttack(killer)).withParameter(VMap.Params.KILLER_ENTITY, killer).withParameter(VMap.Params.LAST_DAMAGE_PLAYER, killer)
        table.getRandomItems(b.create(boss ? VMap.Sets.ENTITY : VMap.Sets.CHEST)).forEach(s => {
          let k = String(s.id)
          got[k] = (got[k] || 0) + 1
        })
      }
      out[name] = got
    })
    return out
  },
  uniques: (server, q) => {
    const out = []
    VMap.Registry.ITEM.forEach(i => { if (i instanceof VMap.Unique) out.push(String(VMap.Registry.ITEM.getKey(i))) })
    return out
  },
  // the bonuses an item really gives while worn or held
  bonuses: (server, q) => {
    const out = {}
    q.items.forEach(row => {
      const got = []
      Item.of(row.id).getAttributeModifiers(VMap.Slot.byName(row.slot)).entries().forEach(e => {
        got.push([String(VMap.Registry.ATTRIBUTE.getKey(e.getKey())), String(e.getValue().getOperation()), e.getValue().getAmount()])
      })
      out[row.id + '/' + row.slot] = got
    })
    return out
  },
  // one item of every mod, to see that an update keeps them
  one_of_each: (server, q) => {
    const out = {}
    VMap.Registry.ITEM.keySet().forEach(k => { if (!out[k.getNamespace()]) out[k.getNamespace()] = String(k) })
    return Object.values(out)
  },
  chest: (server, q) => {
    const c = vLevel(server, 'minecraft:overworld').getBlockEntity(new VMap.BlockPos(q.x, q.y, q.z))
    if (c == null) return null
    const out = []
    for (let i = 0; i < c.getContainerSize(); i++) out.push(String(c.getItem(i).id) + ' x' + c.getItem(i).count)
    return out
  },
  players: (server, q) => {
    const out = {}
    server.players.forEach(p => {
      const items = []
      for (let i = 0; i < p.inventory.getContainerSize(); i++) if (!p.inventory.getItem(i).isEmpty()) items.push(String(p.inventory.getItem(i).id) + ' x' + p.inventory.getItem(i).count)
      const team = VMap.Quests.INSTANCE['getOrCreateTeamData(net.minecraft.world.entity.Entity)'](p)
      const done = []
      VMap.Quests.INSTANCE.collect(VMap.Quest).forEach(x => { if (team.isCompleted(x)) done.push(String(x.getCodeString())) })
      out[String(p.username)] = { items: items, quests: done, health: p.getHealth(), max: p.getMaxHealth(), down: VMap.Revival.isKnockedOut(p), at: [p.x, p.y, p.z] }
    })
    return out
  },
  // Where every item is that one player carries, wears or left in a corpse or on the ground, and which items fly but are not kept on death.
  belongings: (server, q) => {
    const Curios = Java.loadClass('top.theillusivec4.curios.api.CuriosApi')
    const out = { alive: false, player: {}, corpses: [], ground: [], corpseCount: 0, unkeptFliers: [] }
    server.getAllLevels().forEach(level => level.getAllEntities().forEach(e => {
      const kind = String(e.type)
      if (kind == 'corpse:corpse') { out.corpseCount++; e.getDeath().getAllItems().forEach(i => out.corpses.push(String(i.id))) }
      if (kind == 'minecraft:item') out.ground.push(String(e.getItem().id))
    }))
    server.players.forEach(p => {
      if (String(p.username) != q.player) return
      out.alive = p.isAlive()
      for (let i = 0; i < p.inventory.getContainerSize(); i++) if (!p.inventory.getItem(i).isEmpty()) out.player['slot ' + i] = String(p.inventory.getItem(i).id)
      Curios.getCuriosInventory(p).ifPresent(h => h.getCurios().forEach((name, slots) => {
        for (let i = 0; i < slots.getStacks().getSlots(); i++) if (!slots.getStacks().getStackInSlot(i).isEmpty()) out.player[name + ' ' + i] = String(slots.getStacks().getStackInSlot(i).id)
      }))
      const kept = VMap.Registry.ITEM.getTagOrEmpty(Java.loadClass('net.minecraft.tags.ItemTags').create(new VMap.RL('oathfall:kept_wings')))
      const names = {}
      kept.forEach(h => { names[String(h.unwrapKey().get().location())] = true })
      VMap.Registry.ITEM.forEach(item => {
        const id = String(VMap.Registry.ITEM.getKey(item))
        const stack = item.getDefaultInstance()
        if (Java.loadClass('net.minecraft.world.entity.Mob').getEquipmentSlotForItem(stack) == VMap.Slot.CHEST && stack.canElytraFly(p) && !names[id]) out.unkeptFliers.push(id)
      })
    })
    return out
  },
  // The blood moon's horde of each player. "old" first gives them the hours of play the horde waits for.
  hordes: (server, q) => {
    const Hordes = Java.loadClass('net.smileycorp.hordes.hordeevent.capability.HordeSavedData').getData(server.overworld())
    const forecast = Java.loadClass('dev.corgitaco.enhancedcelestials2core.EnhancedCelestials').lunarForecastWorldData(server.overworld()).get()
    const out = { moon: forecast.isEventActive() ? String(forecast.currentLunarEventHolder().unwrapKey().get().location()) : null, time: server.overworld().dayTime() % 24000, players: {} }
    server.players.forEach(p => {
      if (q.old) p.stats.add(VMap.Stats.CUSTOM.get(VMap.Stats.PLAY_TIME), 80000)
      const horde = Hordes['getEvent(net.minecraft.server.level.ServerPlayer)'](p)
      out.players[String(p.username)] = { active: horde.isActive(), monsters: horde.getEntityStrings().toString(), played: p.stats.playTime }
    })
    return out
  },
  quests: (server, q) => {
    const out = []
    VMap.Quests.INSTANCE.collect(VMap.Quest).forEach(x => out.push(String(x.getCodeString())))
    return out
  }
}

ServerEvents.commandRegistry(event => {
  const C = event.commands, A = event.arguments
  event.register(C.literal('verify').requires(s => s.hasPermission(2)).then(C.argument('probe', A.WORD.create(event))
    .executes(ctx => {
    let answer
    try {
      answer = { result: PROBES[A.WORD.getResult(ctx, 'probe')](ctx.source.server, JSON.parse(String(JsonIO.readJson('kubejs/verify-question.json')))) }
    } catch (e) {
      answer = { error: String(e) }
    }
    JsonIO.write('kubejs/verify-answer.json', answer)
    return 1
  })))
})

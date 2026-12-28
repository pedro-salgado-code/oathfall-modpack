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
  StructureTask: Java.loadClass('dev.ftb.mods.ftbquests.quest.task.StructureTask'),
  Heights: Java.loadClass('net.minecraft.world.level.levelgen.Heightmap$Types'),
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
  // does a visit count standing on the ground d blocks east of the place's box; standing on the box itself first
  ring: (server, q) => {
    const level = vLevel(server, q.dim)
    let task = null
    VMap.Quests.INSTANCE.collect(VMap.StructureTask).forEach(t => { if (String(t.getCodeString()) == q.task) task = t })
    const start = level.structureManager().getStartForStructure(null, vStructures(level, [q.id]).get(0).value(), level.getChunk(q.x >> 4, q.z >> 4, VMap.Status.STRUCTURE_STARTS, true))
    const b = new VMap.ArrayList(start.getPieces()).get(0).getBoundingBox()
    const player = VMap.Fake.getMinecraft(level)
    const cz = (b.minZ() + b.maxZ()) >> 1, out = { box: [b.minX(), b.minY(), b.minZ(), b.maxX(), b.maxY(), b.maxZ()], at: {} }
    q.distances.forEach(d => {
      const x = d == 0 ? (b.minX() + b.maxX()) >> 1 : b.maxX() + d
      level.getChunk(x >> 4, cz >> 4)
      const y = level.getHeight(VMap.Heights.MOTION_BLOCKING_NO_LEAVES, x, cz)
      player.setPos(x + 0.5, y, cz + 0.5)
      out.at[d] = [y, task.canSubmit(null, player)]
    })
    return out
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
  // the middle of a place's first real room, which can lie a few chunks from where the place is written down
  room: (server, q) => {
    const level = vLevel(server, q.dim)
    const start = level.structureManager().getStartForStructure(null, vStructures(level, [q.id]).get(0).value(), level.getChunk(q.x >> 4, q.z >> 4, VMap.Status.STRUCTURE_STARTS, true))
    if (start == null || !start.isValid()) return null
    const rooms = []
    new VMap.ArrayList(start.getPieces()).forEach(p => { if (p.getBoundingBox().getYSpan() < 200) rooms.push(p.getBoundingBox().getCenter()) })
    return rooms.length ? { x: rooms[0].getX(), z: rooms[0].getZ() } : null
  },
  // Which visits count for a player? isCompleted would also wait for the missions before it.
  visited: (server, q) => {
    const out = {}
    server.players.forEach(p => {
      const team = VMap.Quests.INSTANCE['getOrCreateTeamData(net.minecraft.world.entity.Entity)'](p), done = []
      VMap.Quests.INSTANCE.collect(VMap.StructureTask).forEach(t => { if (team.getProgress(t) >= t.getMaxProgress()) done.push(String(t.getCodeString())) })
      out[String(p.username)] = done
    })
    return out
  },
  // Would a player get this place's danger title on the ground above a place, and on the floors inside it?
  titles: (server, q) => {
    const level = vLevel(server, q.dim)
    const PM = Java.loadClass('net.dungeon_difficulty.logic.PatternMatching')
    const LD = Java.loadClass('net.dungeon_difficulty.logic.PatternMatching$LocationData')
    const Goal = Java.loadClass('net.dungeon_difficulty.logic.ScalingGoal')
    const start = level.structureManager().getStartForStructure(null, vStructures(level, [q.id]).get(0).value(), level.getChunk(q.x >> 4, q.z >> 4, VMap.Status.STRUCTURE_STARTS, true))
    if (start == null || !start.isValid()) return null
    const at = (x, y, z) => {
      const r = PM.getDifficultyResult(LD.create(level, new VMap.BlockPos(x, y, z)), null, Goal.ENTITY, level)
      if (r == null) return false
      const n = String(r.difficulty().type().name)
      // Another place that really is there may name itself. Only this place counts.
      return String(r.matchId()) == q.id && (n.startsWith('danger') || n.startsWith('boss'))
    }
    const free = (x, y, z) => level.getBlockState(new VMap.BlockPos(x, y, z)).getCollisionShape(level, new VMap.BlockPos(x, y, z)).isEmpty()
    const out = { above: 0, aboveShown: 0, inside: 0, insideShown: 0, room: null }
    let until = Date.now() + 8000
    new VMap.ArrayList(start.getPieces()).forEach(piece => {
      let b = piece.getBoundingBox()
      for (let x = b.minX(); x <= b.maxX(); x += 4) for (let z = b.minZ(); z <= b.maxZ(); z += 4) {
        if (Date.now() > until || level.getChunkSource().getChunkNow(x >> 4, z >> 4) == null) continue
        let ground = Math.min(level.getHeight(VMap.Heights.MOTION_BLOCKING_NO_LEAVES, x, z), level.getHeight(VMap.Heights.OCEAN_FLOOR, x, z))
        out.above++
        if (at(x, ground, z)) { out.aboveShown++; out.example = [x, ground, z] }
        if (b.getYSpan() >= 200) continue
        for (let y = b.minY() + 1; y < b.maxY(); y++) if (y < ground - 4 && !free(x, y - 1, z) && free(x, y, z) && free(x, y + 1, z)) { out.inside++; if (at(x, y, z)) { out.insideShown++; out.room = [x, y, z] } }
      }
    })
    return out
  },
  // Stands a test player on the ground over every room of a place, and on every floor inside its rooms, and asks the visit mission each time.
  // Only looks at land that is already built. "tall" columns are boxes that reach the top of the world, which are no rooms.
  visits: (server, q) => {
    const level = vLevel(server, q.dim)
    let task = null
    VMap.Quests.INSTANCE.collect(VMap.StructureTask).forEach(t => { if (String(t.getCodeString()) == q.task) task = t })
    const start = level.structureManager().getStartForStructure(null, vStructures(level, [q.id]).get(0).value(), level.getChunk(q.x >> 4, q.z >> 4, VMap.Status.STRUCTURE_STARTS, true))
    if (task == null || start == null || !start.isValid()) return null
    const player = VMap.Fake.getMinecraft(level)
    const counts = (x, y, z) => { player.setPos(x + 0.5, y, z + 0.5); return task.canSubmit(null, player) }
    const free = (x, y, z) => level.getBlockState(new VMap.BlockPos(x, y, z)).getCollisionShape(level, new VMap.BlockPos(x, y, z)).isEmpty()
    const out = { above: 0, aboveCounted: 0, inside: 0, insideCounted: 0, example: null, room: null }
    let until = Date.now() + 8000
    new VMap.ArrayList(start.getPieces()).forEach(piece => {
      let b = piece.getBoundingBox()
      for (let x = b.minX(); x <= b.maxX(); x += 3) for (let z = b.minZ(); z <= b.maxZ(); z += 3) {
        if (Date.now() > until || level.getChunkSource().getChunkNow(x >> 4, z >> 4) == null) continue
        let ground = Math.min(level.getHeight(VMap.Heights.MOTION_BLOCKING_NO_LEAVES, x, z), level.getHeight(VMap.Heights.OCEAN_FLOOR, x, z))   // neither leaves nor water
        out.above++
        if (counts(x, ground, z)) { out.aboveCounted++; if (out.example == null) out.example = [x, ground, z] }
        if (b.getYSpan() >= 200) continue
        for (let y = b.minY() + 1; y < b.maxY(); y++) if (y < ground - 4 && !free(x, y - 1, z) && free(x, y, z) && free(x, y + 1, z)) { out.inside++; if (counts(x, y, z)) { out.insideCounted++; out.room = [x, y, z] } }
      }
    })
    return out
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
  // Raids: one villager at a place. "pickup" takes it the way Easy Villagers does, "omen" lets Bad Omen work on a test player there.
  raid: (server, q) => {
    const memories = Java.loadClass('net.minecraft.world.entity.ai.memory.MemoryModuleType'), effects = Java.loadClass('net.minecraft.world.effect.MobEffects')
    const level = server.overworld(), at = new VMap.BlockPos(q.x, q.y, q.z), fake = VMap.Fake.getMinecraft(level), near = []
    fake.setPos(q.x + 0.5, q.y, q.z + 0.5)
    level.getAllEntities().forEach(e => { if (String(e.type) == 'minecraft:villager' && Math.abs(e.x - q.x) < 30 && Math.abs(e.z - q.z) < 30) near.push(e) })
    if (q.act == 'pickup') near.forEach(v => Java.loadClass('de.maxhenkel.easyvillagers.events.VillagerEvents').pickUp(v, fake))
    if (q.act == 'omen') {
      fake.removeAllEffects()
      fake.addEffect(new (Java.loadClass('net.minecraft.world.effect.MobEffectInstance'))(effects.BAD_OMEN, 6000, 1))
      effects.BAD_OMEN.applyEffectTick(fake, 1)
    }
    return { settled: near.some(v => v.getBrain().getMemory(memories.HOME).isPresent()), village: level.isVillage(at), raid: level.getRaidAt(at) != null }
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

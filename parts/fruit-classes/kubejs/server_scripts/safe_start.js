// A new world must not start next to a boss that can kill a new player within a minute.
// Village Spawn Point picks the village closest to 0 0. If a boss lives too close to it, this moves the start to the next village.
// It must also have a shrine with a fruit altar, because that is where a new player gets their fruit.
// No place is moved or removed, and a world that has already been played in is left alone.
const SAFE_START = {
  // bosses that roam or fly: kept further away. Distances are in chunks of 16 blocks.
  // (Skrythe notices players from 100 blocks away)
  roaming: { chunks: 12, ids: [
    'monsterexpansion:ignathos_structure', 'monsterexpansion:skrythe_structure', 'monsterexpansion:rakoth_structure',
    'monsterexpansion:rhyza_structure', 'monsterexpansion:leivekilth_structure',
    'saintsdragons:ignivorus_roost', 'block_factorys_bosses:dragon_tower'] },
  // bosses that stay around their own place
  resident: { chunks: 8, ids: [
    'mowziesmobs:umvuthana_grove', 'mowziesmobs:frostmaw_spawn', 'legendary_monsters:mossy_temple',
    'legendary_monsters:ruined_pyramid', 'legendary_monsters:frostbitten_temple', 'legendary_monsters:cloudy_temple',
    'block_factorys_bosses:yeti_hideout', 'block_factorys_bosses:sandworm_nest',
    'saintsdragons:varasuchus_roost', 'saintsdragons:hakuguma_roost',
    'threateningly_mobs:dracoscorpius_nest', 'threateningly_mobs:worm_nest', 'threateningly_mobs:castylosaurus_nest',
    'threateningly_mobs:flamepalace', 'threateningly_mobs:forestpalace', 'threateningly_mobs:icepalace'] },
  villageSearch: 160,
  seconds: 20   // a host stops a server that hangs for 60 seconds, and the last village can take 15 more
}
const SafeJava = {
  Registries: Java.loadClass('net.minecraft.core.registries.Registries'),
  ChunkPos: Java.loadClass('net.minecraft.world.level.ChunkPos'),
  BlockPos: Java.loadClass('net.minecraft.core.BlockPos'),
  Status: Java.loadClass('net.minecraft.world.level.chunk.ChunkStatus'),
  Context: Java.loadClass('net.minecraft.world.level.levelgen.structure.Structure$GenerationContext'),
  Heightmap: Java.loadClass('net.minecraft.world.level.levelgen.Heightmap$Types')
}

// The structure sets that hold the wanted structures: [{placement, structures}]
function safeSets(level, wanted) {
  const out = []
  level.getChunkSource().getGeneratorState().possibleStructureSets().forEach(set => {
    const mine = []
    set.value().structures().forEach(e => {
      const id = String(e.structure().unwrapKey().get().location())
      if (wanted(id, e.structure())) mine.push({ id: id, structure: e.structure().value() })
    })
    if (mine.length > 0) out.push({ placement: set.value().placement(), structures: mine })
  })
  return out
}

// Works out what would stand in a chunk without creating or saving any land.
function safePlace(level, set, x, z) {
  const source = level.getChunkSource(), state = source.getGeneratorState()
  if (!set.placement.isStructureChunk(state, x, z)) return null
  for (let s of set.structures) {
    let biomes = s.structure.biomes()
    let spot = s.structure.findValidGenerationPoint(new SafeJava.Context(level.registryAccess(), source.getGenerator(), source.getGenerator().getBiomeSource(),
      state.randomState(), level.getStructureManager(), level.getSeed(), new SafeJava.ChunkPos(x, z), level, b => biomes.contains(b)))
    if (spot.isPresent()) return { id: s.id, x: spot.get().position().getX(), z: spot.get().position().getZ(), cx: x, cz: z }
  }
  return null
}

// Another place may have taken the spot, so ask the world itself, the way /locate does.
function safeReal(level, v) {
  let real = false
  level.getChunk(v.cx, v.cz, SafeJava.Status.STRUCTURE_STARTS, true).getAllStarts().forEach((structure, start) => {
    if (start.isValid() && v.names.indexOf(String(level.registryAccess().registryOrThrow(SafeJava.Registries.STRUCTURE).getKey(structure))) >= 0) real = true
  })
  return real
}

function safeThreat(level, groups, x, z) {
  for (let g of groups) {
    for (let set of g.sets) {
      for (let dx = -g.chunks; dx <= g.chunks; dx++) {
        for (let dz = -g.chunks; dz <= g.chunks; dz++) {
          if (dx * dx + dz * dz > g.chunks * g.chunks) continue
          let hit = safePlace(level, set, (x >> 4) + dx, (z >> 4) + dz)
          if (hit != null) return hit
        }
      }
    }
  }
  return null
}

// The closest village around a point that `accept` takes.
function safeVillage(level, sets, x, z, accept) {
  const spots = [], far = SAFE_START.villageSearch, state = level.getChunkSource().getGeneratorState(), names = []
  sets.forEach(set => set.structures.forEach(s => names.push(s.id)))
  for (let dx = -far; dx <= far; dx++) {
    for (let dz = -far; dz <= far; dz++) {
      for (let set of sets) if (set.placement.isStructureChunk(state, (x >> 4) + dx, (z >> 4) + dz)) spots.push({ set: set, dx: dx, dz: dz, d: dx * dx + dz * dz })
    }
  }
  spots.sort((a, b) => a.d - b.d)
  for (let spot of spots) {
    let v = safePlace(level, spot.set, (x >> 4) + spot.dx, (z >> 4) + spot.dz)
    if (v == null) continue
    v.names = names
    if (accept(v)) return v
  }
  return null
}

function safeGroups(level) {
  return [SAFE_START.roaming, SAFE_START.resident].map(g => ({ chunks: g.chunks, sets: safeSets(level, id => g.ids.indexOf(id) >= 0) }))
}

function safeVillageSets(level) {
  return safeSets(level, (id, holder) => holder.tags().anyMatch(t => String(t.location()) == 'minecraft:village'))
}

// The middle of the shrine of a village that the world really has, or null
function safeShrine(level, v) {
  let at = null
  level.getChunk(v.cx, v.cz, SafeJava.Status.STRUCTURE_STARTS, true).getAllStarts().forEach((structure, start) => {
    if (!start.isValid()) return
    start.getPieces().forEach(piece => {
      if (String(piece.getClass().getSimpleName()) == 'SantuarioPiece') at = piece.getBoundingBox().getCenter()
    })
  })
  return at
}

ServerEvents.loaded(event => {
  const level = event.server.overworld()
  if (level.getLevelData().getGameTime() > 0 || !event.server.getWorldData().worldGenOptions().generateStructures()) return
  const began = Date.now(), spawn = level.getSharedSpawnPos(), groups = safeGroups(level)
  let altar = null, plain = null, tried = 0
  let best = safeVillage(level, safeVillageSets(level), spawn.getX(), spawn.getZ(), v => {
    if (Date.now() - began > SAFE_START.seconds * 1000) return true
    // the boss check is quick, building the village to look at it takes seconds
    if (safeThreat(level, groups, v.x, v.z) != null) return false
    tried++
    if (!safeReal(level, v)) return false
    altar = safeShrine(level, v)
    if (altar == null && plain == null) plain = v
    return altar != null
  })
  const searched = Date.now() - began
  if (altar == null) best = plain   // too late or none has a shrine: a safe village without one gets a bare altar
  let home = best == null ? spawn : new SafeJava.BlockPos(best.x, 0, best.z)
  if (altar == null) {
    let bareX = home.getX() + 6, bareZ = home.getZ()
    level.getChunk(bareX >> 4, bareZ >> 4)
    altar = new SafeJava.BlockPos(bareX, level.getHeight(SafeJava.Heightmap.MOTION_BLOCKING_NO_LEAVES, bareX, bareZ), bareZ)
    level.getBlock(altar).set('spmovesets:gacha')
    console.info('[safe start] No village with a shrine in time, so this is a bare altar')
  }
  if (Math.abs(home.getX() - spawn.getX()) > 64 || Math.abs(home.getZ() - spawn.getZ()) > 64) {
    level.getChunk(home.getX() >> 4, home.getZ() >> 4)
    level.setDefaultSpawnPos(home.atY(level.getHeight(SafeJava.Heightmap.MOTION_BLOCKING_NO_LEAVES, home.getX(), home.getZ())), 0)
    console.info(`[safe start] New start: ${best.id} at ${best.x} ${best.z} instead of ${spawn.getX()} ${spawn.getZ()}`)
  }
  event.server.persistentData.putIntArray('start_altar', [altar.getX(), altar.getY(), altar.getZ()])
  console.info(`[safe start] altar at ${altar.getX()} ${altar.getY()} ${altar.getZ()} (villages built: ${tried}, search ${searched} ms, all ${Date.now() - began} ms)`)
})

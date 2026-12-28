// Dungeons Arise places many ordinary monsters with far more health than normal (fort vindicators 60 instead of 24),
// and the pack's act scaling is added on top. This brings them down. Server only. Pedro asked for it on 2026-12-27.
// Value: most base health the kind may have inside a Dungeons Arise place, before the act scaling.
const DUNGEON_CAP = {
  'minecraft:vindicator': 32, 'minecraft:pillager': 32, 'minecraft:evoker': 32, 'minecraft:illusioner': 32,
  'minecraft:zombie': 32, 'minecraft:husk': 32, 'minecraft:drowned': 32, 'minecraft:zombie_villager': 32,
  'minecraft:skeleton': 32, 'minecraft:stray': 32, 'minecraft:wither_skeleton': 32, 'minecraft:creeper': 32,
  'minecraft:blaze': 32, 'minecraft:phantom': 32, 'minecraft:spider': 32, 'minecraft:cave_spider': 32,
  'minecraft:piglin': 32, 'minecraft:piglin_brute': 50, 'minecraft:hoglin': 40, 'minecraft:ravager': 100
}
// Strongest melee hit (monster plus weapon) before the act scaling. A vanilla vindicator has 13.
const DUNGEON_HIT = 7.3

const DungeonMC = {
  Attributes: Java.loadClass('net.minecraft.world.entity.ai.attributes.Attributes'),
  Modifier: Java.loadClass('net.minecraft.world.entity.ai.attributes.AttributeModifier'),
  Operation: Java.loadClass('net.minecraft.world.entity.ai.attributes.AttributeModifier$Operation'),
  Registries: Java.loadClass('net.minecraft.core.registries.Registries'),
  UUID: Java.loadClass('java.util.UUID')
}
const DUNGEON_HIT_ID = DungeonMC.UUID.fromString('6f0c3c5e-2b1a-4f57-9a43-0a7f0d2e9c11')

function inDungeonPlace(mob) {
  let level = mob.level
  let names = level.registryAccess().registryOrThrow(DungeonMC.Registries.STRUCTURE)
  return level.structureManager().getAllStructuresAt(mob.blockPosition()).keySet().toArray()
    .some(s => String(names.getKey(s)).startsWith('dungeons_arise:'))
}

function toneDown(mob, cap) {
  if (mob.persistentData.contains('oathfall_elite') || !inDungeonPlace(mob)) return
  let health = mob.getAttribute(DungeonMC.Attributes.MAX_HEALTH)
  if (health.getBaseValue() > cap) {
    let share = mob.health / mob.maxHealth
    health.setBaseValue(cap)
    mob.setHealth(mob.maxHealth * Math.min(1, share))
    let knock = mob.getAttribute(DungeonMC.Attributes.KNOCKBACK_RESISTANCE)
    if (knock.getBaseValue() > 0) knock.setBaseValue(0)
  }
  let attack = mob.getAttribute(DungeonMC.Attributes.ATTACK_DAMAGE)
  if (attack == null || attack.getModifier(DUNGEON_HIT_ID) != null) return
  let hit = attack.getBaseValue()
  attack.getModifiers().toArray().forEach(m => { if (String(m.getOperation()) == 'ADDITION') hit += m.getAmount() })
  if (hit > DUNGEON_HIT) {
    attack.addPermanentModifier(new DungeonMC.Modifier(DUNGEON_HIT_ID, 'oathfall dungeon hit', DUNGEON_HIT / hit - 1, DungeonMC.Operation.MULTIPLY_TOTAL))
  }
}

// Also runs when a saved monster is loaded again, so places that are already built get the same.
Object.keys(DUNGEON_CAP).forEach(kind => {
  EntityEvents.spawned(kind, event => {
    let uuid = event.entity.uuid, level = event.level
    // Later, so that the weapon is in its hand and its land is fully loaded.
    event.server.scheduleInTicks(5, () => {
      let mob = level.getEntity(uuid)
      if (mob != null && mob.isAlive()) toneDown(mob, DUNGEON_CAP[kind])
    })
  })
})

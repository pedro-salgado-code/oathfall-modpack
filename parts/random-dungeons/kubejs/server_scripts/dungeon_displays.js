// The ready-made rooms show off netherite armor, nether stars and diamond swords on armor stands and in item frames.
// The mod only protects blocks, so players could take them. This makes them decoration. The mod's own keys and pearls stay free.
EntityEvents.spawned(event => {
  const { entity, level } = event
  if (String(level.dimension) != 'dimdungeons:dungeon_dimension') return
  const type = String(entity.type)
  if (type == 'minecraft:armor_stand') {
    let nbt = entity.nbt
    if (String(nbt.HandItems).includes('dimdungeons:') || String(nbt.ArmorItems).includes('dimdungeons:item')) return
    entity.mergeNbt({ Invulnerable: true, DisabledSlots: 4144959 })
  } else if (type == 'minecraft:item_frame' || type == 'minecraft:glow_item_frame') {
    if (String(entity.nbt.Item).includes('dimdungeons:')) return
    entity.mergeNbt({ Invulnerable: true, Fixed: true })
  }
})

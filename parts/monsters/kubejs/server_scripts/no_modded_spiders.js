// Pedro wants no spiders except Minecraft's own. The monster lists no longer hold these four. This script stops what a world
// that was already played in still has: spawners in finished places, and spiders saved with the land.
const MODDED_SPIDERS = ['shadow_spider', 'ice_weaver', 'cave_hunter', 'ice_brood_mother'].map(n => 'threateningly_mobs:' + n)

MODDED_SPIDERS.forEach(id => EntityEvents.spawned(id, event => event.cancel()))

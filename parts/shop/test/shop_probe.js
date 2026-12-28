// Test only, never shipped. /shoptest <buy|seals|look> <player> writes kubejs/shoptest.json
const ST = {
  File: Java.loadClass('dev.ftb.mods.ftbquests.quest.ServerQuestFile'),
  Team: Java.loadClass('dev.ftb.mods.ftbquests.quest.TeamData'),
  Pos: Java.loadClass('net.minecraft.core.BlockPos'),
  Dir: Java.loadClass('net.minecraft.core.Direction'),
  Vec: Java.loadClass('net.minecraft.world.phys.Vec3'),
  Hit: Java.loadClass('net.minecraft.world.phys.BlockHitResult'),
  Ctx: Java.loadClass('net.minecraft.world.item.context.UseOnContext'),
  Hand: Java.loadClass('net.minecraft.world.InteractionHand'),
  AABB: Java.loadClass('net.minecraft.world.phys.AABB')
}
const COIN_ID = 'kubejs:oath_coin'
function stShop() { let found = null; ST.File.INSTANCE.getAllChapters().forEach(c => { if (String(c.getFilename()) == 'shop') found = c }); return found }
function stBag(p) { let o = {}; p.inventory.allItems.forEach(s => { let k = String(s.id); o[k] = (o[k] || 0) + s.count }); return o }
function stBuy(p, data, quest, extraCoins) {
  let task = quest.getTasks().iterator().next(), price = Number(task.getMaxProgress())
  p.inventory.clear()
  let left = price + extraCoins
  while (left > 0) { p.inventory.add(Item.of(COIN_ID, Math.min(left, 20))); left -= 20 }   // many small stacks, the case that bought twice
  let started = data.canStartTasks(quest)
  if (started) ST.File.INSTANCE.withPlayerContext(p, () => task.submitTask(data, p))
  let paid = data.isCompleted(quest), out = { price: price, open: started, paid: paid, got: {} }
  if (paid) quest.getRewards().forEach(r => {
    let kind = String(r.getType().getTypeId())
    if (kind.endsWith('choice')) {
      let w = r.getTable().getWeightedRewards(); out.choices = w.size()
      if (data.markRewardAsClaimed ? true : true) { w.get(0).getReward().claim(p, false); data.claimReward(p, r, false) }
    } else data.claimReward(p, r, false)
  })
  let bag = stBag(p); out.left = bag[COIN_ID] || 0; delete bag[COIN_ID]; out.got = bag; out.again = !data.isCompleted(quest)
  return out
}
ServerEvents.commandRegistry(event => {
  const { commands: C, arguments: A } = event
  const run = (name, fn) => C.literal(name).then(C.argument('player', A.PLAYER.create(event)).executes(ctx => {
    let p = A.PLAYER.getResult(ctx, 'player'), out
    try { out = fn(p) } catch (e) { out = { error: String(e) + ' ' + e.stack } }
    JsonIO.write('kubejs/shoptest.json', out); return 1
  }))
  event.register(C.literal('shoptest').requires(s => s.hasPermission(2))
    .then(run('buy', p => { let d = ST.Team.get(p), o = {}; stShop().getQuests().forEach(q => { o[String(q.getRawTitle())] = stBuy(p, d, q, 30) }); return { goods: o } }))
    .then(run('seal', p => {   // uses the seal in the main hand on the ground two blocks ahead
      let at = new ST.Pos(p.x | 0, 200, (p.z | 0) + 12), s = p.mainHandItem
      let hit = new ST.Hit(new ST.Vec(at.x + .5, 201, at.z + .5), ST.Dir.UP, at, false)
      return { used: String(s.useOn(new ST.Ctx(p, ST.Hand.MAIN_HAND, hit))) }
    }))
    .then(run('near', p => { let o = { list: [] }; p.level.getEntities(p, new ST.AABB(p.x - 60, 150, p.z - 60, p.x + 60, 260, p.z + 60)).forEach(e => { if (e.isLiving()) o.list.push({ id: String(e.type), name: String(e.name.string), custom: e.customName != null, health: e.health, y: e.y }) }); return o })))
})
ServerEvents.commandRegistry(event => {
  const { commands: C, arguments: A } = event
  event.register(C.literal('shopspawner').requires(s => s.hasPermission(2)).then(C.argument('player', A.PLAYER.create(event)).executes(ctx => {
    let p = A.PLAYER.getResult(ctx, 'player'), at = new ST.Pos(p.x | 0, 201, (p.z | 0) + 2)
    let hit = new ST.Hit(new ST.Vec(at.x + .5, 201.5, at.z), ST.Dir.NORTH, at, false)
    let r = p.gameMode.useItemOn(p, p.level, p.mainHandItem, ST.Hand.MAIN_HAND, hit)
    p.tell(String(r)); return 1
  })))
})

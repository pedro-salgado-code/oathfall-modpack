const IT_Q = Java.loadClass('dev.ftb.mods.ftbquests.quest.ServerQuestFile')
const IT_Item = Java.loadClass('dev.ftb.mods.ftbquests.quest.reward.ItemReward')
const IT_Random = Java.loadClass('dev.ftb.mods.ftbquests.quest.reward.RandomReward')
const IT_Choice = Java.loadClass('dev.ftb.mods.ftbquests.quest.reward.ChoiceReward')
const IT_Reg = Java.loadClass('net.minecraft.core.registries.BuiltInRegistries')
const IT_AABB = Java.loadClass('net.minecraft.world.phys.AABB')
const IT_Ent = Java.loadClass('net.minecraft.world.entity.item.ItemEntity')
function itId(s) { return String(IT_Reg.ITEM.getKey(s.getItem())) }
function itCount(p) {
  let inv = {}, ground = {}; let ents = 0, maxAge = 0
  let c = p.inventory
  for (let i = 0; i < c.getContainerSize(); i++) { let s = c.getItem(i); if (!s.isEmpty()) inv[itId(s)] = (inv[itId(s)] || 0) + s.getCount() }
  p.level.getEntitiesOfClass(IT_Ent, new IT_AABB(p.x - 60, p.y - 60, p.z - 60, p.x + 60, p.y + 60, p.z + 60)).forEach(e => {
    let s = e.getItem(); ground[itId(s)] = (ground[itId(s)] || 0) + s.getCount(); ents++; maxAge = Math.max(maxAge, e.getAge())
  })
  return { inv: inv, ground: ground, entities: ents, maxAge: maxAge }
}
function itRewards(p) {
  let data = IT_Q.INSTANCE['getOrCreateTeamData(net.minecraft.world.entity.Entity)'](p), out = []
  IT_Q.INSTANCE.forAllQuests(q => { if (data.isCompleted(q)) q.getRewards().forEach(r => out.push([q, r])) })
  return { data: data, list: out }
}
ServerEvents.commandRegistry(event => {
  let C = event.commands, A = event.arguments
  event.register(C.literal('invtest').requires(s => s.hasPermission(2)).then(C.argument('op', A.WORD.create(event)).executes(ctx => {
    let server = ctx.source.server, op = A.WORD.getResult(ctx, 'op')
    let out
    try {
      let p = null; server.players.forEach(x => p = x)
      if (op == 'count') out = itCount(p)
      else if (op == 'expect') {
        let all = itRewards(p); out = { all: {}, excluded: {}, types: {}, unclaimed: 0 }
        all.list.forEach(pair => {
          let r = pair[1], t = String(r.getType().getTypeId()), ex = r.getExcludeFromClaimAll()
          out.types[t + (ex ? ' (not in Claim All)' : '')] = (out.types[t + (ex ? ' (not in Claim All)' : '')] || 0) + 1
          if (!all.data.isRewardClaimed(p.uuid, r)) out.unclaimed++
          if (r instanceof IT_Item) { let m = ex ? out.excluded : out.all, id = itId(r.getItem()); m[id] = (m[id] || 0) + r.getCount() }
        })
      } else if (op == 'rest') {
        let all = itRewards(p); out = { claimed: 0, choices: 0, gave: {}, errors: [] }
        all.list.forEach(pair => {
          let r = pair[1]
          if (all.data.isRewardClaimed(p.uuid, r)) return
          if (r instanceof IT_Choice) {
            let first = r.getTable().getWeightedRewards().get(0).getReward()
            if (first instanceof IT_Item) { let id = itId(first.getItem()); out.gave[id] = (out.gave[id] || 0) + first.getCount() }
            first.claim(p, false); all.data.markRewardAsClaimed(p.uuid, r, Date.now()); out.choices++
          } else { all.data.claimReward(p, r, false); out.claimed++ }
        })
      }
    } catch (e) { out = { error: String(e) + ' ' + e.stack } }
    JsonIO.write('kubejs/invtest.json', out)
    return 1
  })))
})

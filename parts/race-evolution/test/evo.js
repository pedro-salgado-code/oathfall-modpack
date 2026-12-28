const EV = { T: Java.loadClass('net.elementary.races.talents.TalentService'), S: Java.loadClass('net.elementary.races.subraces.SubraceService'), P: Java.loadClass('net.elementary.races.RelicProgress'),
 F: Java.loadClass('dev.ftb.mods.ftbquests.quest.ServerQuestFile') }
function evoRun(server, w) {
    let out = {}
    try {
            let p = null; server.players.forEach(x => { p = x })
      if (w[0] == 'buy') EV.T.buy(p, w[1], EV.T.state(p).revision())
      if (w[0] == 'recipes') { let n = []; server.getRecipeManager().getRecipes().forEach(r => { let i = String(r.getId()); if (i.startsWith('rpgpack_race_evolution')) n.push(i + '=' + r.getResultItem(server.registryAccess()).id) }); out.recipes = n }
      if (w[0] == 'state') {
        let s = EV.T.state(p)
        out = { earned: s.earned(), ranks: String(s.ranks()), sub: String(EV.S.id(p)), consecrated: String(EV.P.get(server).player(p.getUuid()).consecrated()), eligible: EV.S.eligible(p), pos: [p.x, p.y, p.z], hand: String(p.mainHandItem.id), items: [] }
        for (let i = 0; i < p.inventory.getContainerSize(); i++) if (!p.inventory.getItem(i).isEmpty()) out.items.push(String(p.inventory.getItem(i).id) + ' x' + p.inventory.getItem(i).count)
      }
      if (w[0] == 'done') { let team = EV.F.INSTANCE['getOrCreateTeamData(net.minecraft.world.entity.Entity)'](p); out = {}; w.slice(1).forEach(k => { let o = EV.F.INSTANCE.getQuest(EV.F.INSTANCE.getID(k)); out[k] = o == null ? null : team.isCompleted(o) }) }
    } catch (e) { out = { error: String(e) } }
    return out
}
ServerEvents.commandRegistry(event => {
  const C = event.commands, A = event.arguments
  event.register(C.literal('evo').then(C.argument('q', A.GREEDY_STRING.create(event)).executes(ctx => {
    JsonIO.write('kubejs/evo.json', evoRun(ctx.source.server, String(A.GREEDY_STRING.getResult(ctx, 'q')).split(' '))); return 1 })))
})

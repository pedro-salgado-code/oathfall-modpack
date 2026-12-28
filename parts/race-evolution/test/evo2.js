const E2 = { T: Java.loadClass('net.elementary.races.talents.TalentService'), S: Java.loadClass('net.elementary.races.subraces.SubraceService'), R: Java.loadClass('net.elementary.races.RelicService'),
 C: Java.loadClass('net.elementary.races.RelicConfig'), ST: Java.loadClass('net.elementary.races.talents.SubraceTalents'), H: Java.loadClass('net.minecraft.world.InteractionHand'), B: Java.loadClass('net.minecraft.core.BlockPos') }
function e2run(server, w) {
  let p = null, out = {}; server.players.forEach(x => { p = x })
  try {
    if (w[0] == 'clear') { E2.C.RITUAL_SECONDS.clearCache(); E2.S.adminSet(p, '') }
    if (w[0] == 'talents') {
      let tree = E2.T.tree(w[1]), b = tree.branches().get(0)
      for (let n = 0; n < 12; n++) tree.talents().forEach(t => { if (t.branch() == b && !(t.isFinal() && E2.T.state(p).ranks().containsKey(t.id()))) { let sp = 0; E2.T.state(p).ranks().values().forEach(v => { sp += Number(v) }); if (t.isFinal() ? sp == 7 : sp < 7) E2.T.buy(p, t.id(), E2.T.state(p).revision()) } })
      out = { ranks: String(E2.T.state(p).ranks()), eligible: E2.S.eligible(p) }
    }
    if (w[0] == 'offer') { E2.R.offerRitual(p, E2.H.MAIN_HAND, new E2.B(5, 201, 0)); let n = E2.R.pendingConfirmation(p.getUuid()); out = { offer: n.isPresent(), begun: n.isPresent() ? E2.R.confirm(p, n.get()) : false } }
    if (w[0] == 'choose') { let n = E2.S.pendingOffer(p.getUuid()); let ids = []; E2.ST.forRace(w[1]).forEach(d => ids.push(String(d.id()))); out = { ids: ids, chosen: n.isPresent() ? E2.S.choose(p, n.get(), ids[0]) : false, now: String(E2.S.id(p)) } }
  } catch (e) { out = { error: String(e) } }
  return out
}
ServerEvents.commandRegistry(event => { const C = event.commands, A = event.arguments
  event.register(C.literal('evox').then(C.argument('q', A.GREEDY_STRING.create(event)).executes(ctx => { JsonIO.write('kubejs/evo.json', e2run(ctx.source.server, String(A.GREEDY_STRING.getResult(ctx, 'q')).split(' '))); return 1 }))) })

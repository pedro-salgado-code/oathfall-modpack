// Creating land ahead of time (Chunky) waits while someone plays and goes on by itself when the server is empty.
// It acts only when someone joins and one minute after the last player left or the server started, so commands typed by hand keep working.
let chunkyWait = 60

PlayerEvents.loggedIn(event => {
  chunkyWait = -1
  event.server.runCommandSilent('chunky pause')
})

ServerEvents.tick(event => {
  if (event.server.tickCount % 20 != 0) return
  if (event.server.players.size() > 0) { chunkyWait = 60; return }
  if (chunkyWait > 0 && --chunkyWait == 0) {
    event.server.runCommandSilent('chunky continue')
  }
})

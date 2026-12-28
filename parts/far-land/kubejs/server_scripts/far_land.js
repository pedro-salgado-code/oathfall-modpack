// Distant Horizons 3.5.0 often misses its greeting when a player joins, and then the server never sends far land.
// Changing any of its server settings sends the greeting again, so this switches a harmless one between two values.
// Slow computers can miss the first tries, so it repeats for five minutes after each join.
let farLandRate = 20

PlayerEvents.loggedIn(event => {
  const server = event.server
  for (let ticks of [200, 800, 1800, 3600, 6000]) {
    server.scheduleInTicks(ticks, () => {
      farLandRate = farLandRate == 20 ? 21 : 20
      server.runCommandSilent('dh config generation.requestRateLimit ' + farLandRate)
    })
  }
})

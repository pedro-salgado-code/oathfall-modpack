let zzn = 0
ClientEvents.tick(e => {
  if (++zzn % 100 != 0) return
  e.level.getEntities().forEach(en => {
    if (!String(en.type).startsWith('saintsdragons:')) return
    let p = en.getParts()
    if (p == null) return
    console.info('zzc ' + en.type + ' parent ' + en.id + ' first part ' + p[0].id + ' last ' + p[p.length-1].id)
  })
})

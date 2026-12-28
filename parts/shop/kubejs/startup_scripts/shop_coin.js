// The money of the quest book's shop. Never rename it: players own these.
StartupEvents.registry('item', event => {
  event.create('oath_coin').displayName('Oath Coin').tooltip('Spend it in the Oath Market tab of the quest book.')
})

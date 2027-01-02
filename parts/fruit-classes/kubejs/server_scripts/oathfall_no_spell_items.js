// Spells are off, so what only served spells can no longer be made: runes, rune pouches, spell books and their table.
ServerEvents.recipes(event => {
  event.remove({ mod: 'runes' })
  event.remove({ output: /^more_rpg_classes:\w+_stone$/ })
  event.remove({ output: ['spell_engine:spell_binding', 'spell_engine:spell_book', 'spell_engine:spell_scroll'] })
})
// Villages are built with the table. It stays as decoration: opening it could still make a spell book
BlockEvents.rightClicked('spell_engine:spell_binding', event => {
  event.player.displayClientMessage(Text.gray('There are no spells to learn here. Your power comes from your fruit.'), true)
  event.cancel()
})

# Cats

Tamed cats become real companions: they can be dressed, carried on the shoulder, given a bed and bowl, and brought back after death. For the version after 0.8.0.

## What the player gets
- Every cat in the world becomes an improved cat with its own health (20 to 35), favorite food and one of five small talents. Existing tamed cats are converted and keep their look, name and collar.
- Tame with raw cod or salmon. Dye the collar, craft armor in iron, gold, diamond and netherite (fish plus metal), craft beds in 16 colors and a food bowl.
- Alt+C picks up a standing cat you look at, Alt+V puts it down. One cat fits on each shoulder. A sitting cat must stand up first (right-click with an empty hand).
- A cat that dies leaves its collar in the owner's bag, or at the owner's feet when the bag is full. Use the collar on the ground and the cat is back with its armor.
- A following cat that is left far behind comes to its owner by itself, in the same dimension and when the owner stands on safe ground. It does not go through portals or to another dimension: carry it.

## Files
- `mods.json`: Cozy's Improved Cats 2.3, Carry Cats 2.5, Critter Armory 0.6.5. All needed on both sides.
- `mods/oathfall-cats-1.0.0.jar`: our own small mod, needed on both sides, source in `source/`. Never ship Cozy's 2.3 without it.
- `config/cozys_improved_cats-common.toml`: changed from the mod's defaults: `allowVanillaTaming`, `preventAnyFriendlyFireToCat` and `bedRevivalEnabled` are true.

## To merge
- Add to `balance/keybindings.py`: `"key.shouldercats.pickup_shoulder_cat"` = Alt+C and `"key.shouldercats.drop_shoulder_animals"` = Alt+V. The lines in `keybindings.txt` must end in `:ALT` instead of `:NONE`:
  `key_key.shouldercats.pickup_shoulder_cat:key.keyboard.c:ALT`
  `key_key.shouldercats.drop_shoulder_animals:key.keyboard.v:ALT`
  The mod's defaults, B and G, clash with the backpack and Curios.
- These mods stay in the world: taking Cozy's Improved Cats out later deletes cats unless its converter is run first.

## Why our own small mod
- Cozy's 2.3 (the newest) stops the whole server when a following cat was left behind in unloaded land and tries to return to its owner. Seen on this pack with a crash report. The follow goal reads the owner before looking it up. `KnowOwnerMixin` looks the owner up first.
- Cozy's protection against friends only covers a direct click. Damage from a player by other ways reached the cat. Our mod cancels all damage a player deals to a tamed cat. Monsters and bosses can still hurt it.
- It asks for exactly Cozy's 2.3. When Cozy's is updated, check if the crash is gone and rebuild with `source/oathfall-cats/build.sh`.

## Tested on 0.8.0 with a real server and one real client (these mods plus ours)
- Conversion of normal cats, taming with raw cod, collar dye, armor, two cats on the shoulders.
- A cat on the shoulder stayed there through hits, a trip to the Nether, being knocked out, a real death and respawn, and a server restart.
- Revival with the collar, also after a fall into the void and with a full bag. Armor and name came back.
- A cat with a linked bed came back at the bed when its collar burned in lava. The player must place the bed, a bed set by command does not link.
- The crash happened without our mod and did not happen with it, on the same jump of 3,000 blocks. The cat arrived within about 10 seconds.
- A zombie, skeleton, spider and Naturalist lion near three cats for 15 seconds: no cat was hurt.
- No loot lists are changed by these mods except fishing (5% of cod and salmon become Ancient Fish), and the animal armor fits no player.
- Default keys Alt+C and Alt+V load in a new game folder. About 8 ms per server tick with five cats.

## Not tested
- Two real players, boss fights with a cat, real flight with wings (only long teleports), and the waystone menu itself.
- The full checks in `../verify/`: run them on the merged version.
- On the shoulder the armor is not drawn. The cat still has it.

## Compared and left out
- Domestication Innovation: 35 collar enchantments for all pets, also fighting ones. Last updated in 2023, and strong pets could upset our balance.
- Cat Companions+: armor and weapons for cats that fight. New and little used (about 1,100 downloads).
- Simply Cats: its cats don't follow the player.
- Waystones Pets Addon: not needed inside one dimension, because a left-behind cat returns by itself.

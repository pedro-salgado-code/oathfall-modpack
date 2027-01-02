# White world on the Mac (Pedro, 2027-01-02)
On Pedro's girlfriend's Mac (M1 Pro, fruit version, no shader pack) the world turns pure white while the hands and the HUD stay.
Her log has no error, so something paints over the finished world before the hands are drawn. The cause is not proven yet.
Turning Distant Horizons' Vanilla Fade Mode to NONE, and later its rendering off completely, did not help.
Pedro: it starts when the two players come into or leave each other's range. Her race (Lupine, always with night vision) and fruit (Vita) are in the screenshot.

`oathfall-mac-1.1.0.jar` goes in the `mods` folder of the Mac only. It does nothing on other computers, and the server does not need it.
1. It turns off the light that fruit moves throw on the world (`FxLights` of SPMovesets 2.1), the main suspect. The moves themselves still show.
2. Once a second it looks at nine points of the finished world. If all are pure white, it looks after every drawing step of the next picture and
   names the first white step, in the chat and in `logs/latest.log` (search for `WHITE WORLD`). The log also has the fog, whether the far land is on,
   and the fruit lights. At most one report every 15 seconds.

3. In that same picture it also looks after every single shape. The shape that turned the world white is named (`PAINTED WHITE BY`) and is not drawn
   again for 10 minutes, so the world should come back by itself within about a second.
4. Shapes with a broken position ("not a number") are taken out before they are drawn and logged (`BROKEN shape`). A broken camera, lens or fog
   is logged too (`BROKEN VIEW`). One such line right after joining is normal: the first picture has no lens yet.

Reading the report: "after after_particles, last good step: before after_particles" means a mod painted it during that step's event.
"before X, last good step: after Y" means the game itself, or a mod that changes it (such as Distant Horizons), painted it between the two steps.

## Tested in a real game with the fruit version (Linux, software graphics, `-Doathfall.mac=true`)
- Painted white on purpose after the particles (`test/fake-white`): the right step was named, in the chat and in the log.
- A broken fruit light (strength "not a number") did not turn the world white here, so this test does not prove that suspect.
- One huge white shape over the world (`test/fake-white`, Dolphin's Grace): it looked like Pedro's screenshot, was named, left out, and the world came back. Creatures were still drawn.
- A shape with broken corners (Conduit Power) was taken out and logged.
- Two players, one Lupine with Vita and one Lectro using moves, going in and out of range underground: no white on Linux. So the real cause is still open.
- Not tested: a real Mac, fruits 0.7.2.

Build: `source/oathfall-mac/build.sh <Forge libraries> <out.jar>`. `test/fake-white` is for tests only, never ship it.

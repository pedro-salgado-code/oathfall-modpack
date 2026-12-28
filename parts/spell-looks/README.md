# New look for spells (part, trial on 0.9.3, 2026-12-28). Waiting for Pedro's verdict; not in a version.
Water trial: Waterballs, Springwater, Healing Rain Cloud. Effects and sounds only.
- `make.py <elemental_wizards jar>` writes config/openloader/data (spell files, needed on the server) and config/openloader/resources (our shapes, needed by every player). It stops if anything but looks or sounds changed. `art.py` draws the shapes and textures.
- `water-spells-before-after.mp4`: today and new, no shader.
- Damage: same numbers per hit today and new (waterball, springwater, rain on husks).
- Found: the more_rpg_classes water particles never draw, even with /particle. make.py uses stand-ins. Cause not looked into; earth, wind and air likely have the same.
- Test scripts: test-scripts/ (paths are /tmp/sl and /tmp/wl/verify). A test staff needs NBT spell_engine:{spell_container:{access:"MAGIC",spell_ids:[..]}}.
- Not tested: shaders, two players, Pedro's PC, parts/verify, sounds.

## Round 2 (2026-12-28): Water Whip, less clutter, first person
- Added aqua_water_whip (new `lash` and `strike` models). Clip: water-spells-first-person.mp4 (first person and third person).
- Pedro said effects were "eating the player": removed camera-facing blobs, ground glows, swirls and mist at the caster; big
  magic_frost particles gone; spell_engine particles need `scale` 0.35-0.4 near the eyes; ground shapes start wide (grow 0.55+),
  and a heal on the caster draws no rising water. A short white flash under the feet remains in Springwater.
- config/jade/hide-entities.json (players): stops the Jade tooltip naming the effect models. It is a whole copy of the pack's
  list plus spell_engine:spell_model_effect; ship it with the resource pack.
- Damage: make.py still asserts only looks and sounds differ.
- Filming: test-scripts/ (stage.py new|old, run.py, first.py, third.py). Springwater has a cooldown: wait 45 s between takes.

**ABANDONED by Pedro 2026-12-28:** no effect changes to the current RPG Series spells. Never merge this part.

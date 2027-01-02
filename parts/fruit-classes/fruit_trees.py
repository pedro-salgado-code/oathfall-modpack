"""The trees of the fruits, one for each, and what every upgrade in them does. A player sees the tree of the fruit they have.
make_files.py writes the trees; build.sh writes the effects into the jar (fruit_trees.py --jar), where FruitTree.java carries them out.

Every tree has the same form: the passive, then the moves in a line, in the order they are earned, and below each move two upgrades that make it stronger and then
a choice between two talents. The first three moves end in one group and the others in the second, whatever group they are written in. Each ends in something for all moves and a last upgrade, and only one of the two can be had.
The passive and the moves cost nothing: FruitTree.java gives them as they are earned, and it shares out the points.

An effect belongs to the upgrade it stands in, and to that upgrade's move unless it says `move`. In a last upgrade it is for all moves.
What each kind does is at Effect in FruitTree.java. `within` names methods of the mod (or Class.method): only hits made there count.
number() changes a number in the mod's code for players who have the upgrade; Tuning.java does it, and the game stops if a number is gone."""
import json, os, sys
from mastery import Tree

BUYABLE, TALENT_COST, LAST_COST = 20, 2, 3   # 15 from the sharing and 5 from bosses, see Growth.java
PATH, LANE = 58, 15   # narrower than Weapon and Body: six or seven moves side by side
ICONS = "spmovesets:textures/ui/abilities/{}.png"
POWER = 0.08
FIRST = 3   # the moves of the first group, by number: the others belong to the second
PICTURES = "oathfall_fruits:textures/tree/{}/{}.png"   # drawn by tree_icons.py

def effect(kind, **more): return dict(kind=kind, **more)
def hit(by, within=None, when=None, move=None): return effect("hit", by=by, within=within, when=when, move=move)
def wait(times, shift=None): return effect("wait", by=times, shift=shift)
def cost(times): return effect("cost", by=times)
def charges(only=None, move=None): return effect("charges", only=only, move=move)
def sooner(seconds, most, within=None): return effect("sooner", by=seconds, most=most, within=within)
def energy(by, most, within=None): return effect("energy", by=by, most=most, within=within)
def heal(by, most, within=None): return effect("heal", by=by, most=most, within=within)
def foe(name, seconds, level=1, within=None): return effect("foe", effect=name, seconds=seconds, level=level, within=within)
def after(name, seconds, level=1): return effect("after", effect=name, seconds=seconds, level=level)
def rage(by, seconds, move=None): return effect("rage", by=by, seconds=seconds, move=move)
def kill(what, by): return effect("kill_" + what, by=by)
def static(by, seconds): return effect("static", by=by, seconds=seconds)
def number(place, was, who, to, which=None): return dict(place=place, was=str(was), who=who, to=str(to), which=which)

# A move is (name, icon, two talents), in the order of the keys. A talent is (id, name, text, effects...).
# QUIET moves do no damage: their first two upgrades make them come back sooner instead.
QUIET = {("ope", 1), ("ope", 3), ("vita", 1)}

TREES = {
    "lectro": dict(name="Lectro", groups=[
        dict(id="flash", name="Flash", about="For those who are gone before the thunder.", gives="sooner", moves={
            1: ("Thunder Clap", "thunder_clap", [
                ("double", "Double Clap", "Thunder Clap has 2 charges.", charges()),
                ("chain", "Chain Reaction", "Thunder Clap jumps to enemies nearby every second use, not every fourth.",
                    number("Lectro/Ab1/Lectro_Ab1.cast", 4, "player", 2), number("Lectro/Ab1/Lectro_Ab1.syncCharges", 4, "player", 2))]),
            3: ("Ultra-charge", "electric_charge", [
                ("meteor", "Meteor Fall", "The crash at the end hits 25% harder and reaches 2 blocks farther.",
                    hit(.25, "meteor"), number("Lectro/Ab3/EffectAb3.meteor", 4.5, "entity", 6.5)),
                ("overrun", "Overrun", "Every hit while you run brings Ultra-charge back 1 second sooner, up to 8 seconds.", sooner(1, 8, "dash"))]),
            5: ("God of Lightning", "spark_mode", [
                ("eternal", "Eternal Storm", "God of Lightning lasts 30 seconds, not 20.",
                    number("Lectro/Ab5_God/Lectro_SparkMode.executeSparkMode", 400, "player", 600), number("Lectro/Ab5_God/Lectro_SparkMode.executeSparkMode", 400.0, "player", 600.0)),
                ("blinks", "Long Chain", "You can chain 5 blinks, not 3.", number("Lectro/Ab5_God/EffectSparkMode.dash", 2, "player", 4, [1]))])},
            last=("twin", "Never Still", "Ultra-charge has 2 charges, and every move you start makes you faster for 4 seconds.", charges(move=3), after("speed", 4))),
        dict(id="storm", name="Storm", about="For those who let the thunder do the work.", gives="cheaper", moves={
            2: ("Spark", "electric_cannon", [
                ("fourth", "Fourth Shot", "Spark has 4 shots, not 3, and costs 25% less energy.", number("Lectro/Ab2/Lectro_Ab2.executeElectricCannon", 3, "player", 4), cost(.75)),
                ("rings", "Wide Awake", "Spark with Shift hits 25% harder and comes back 25% sooner.", hit(.25, "wave"), wait(.75, shift=True))]),
            4: ("Absorption", "thunderslash", [
                ("blood", "Blood Current", "Absorption heals you twice as much.",
                    number("Lectro/Ab4/EffectAb4.tickSlashes", .15, "player", .3), number("Lectro/Ab4/EffectAb4.tickShocks", .15, "player", .3)),
                ("shell", "Thunder Shell", "Every hit you absorb adds twice as much to the last slash.", number("Lectro/Ab4/EffectAb4.finale", .4, "player", .8))]),
            6: ("Electric Orb", "thunderorb", [
                ("critical", "Critical Mass", "The explosion of the orb hits 25% harder.", hit(.25, "startImpact impact")),
                ("arcs", "Arc Field", "The orb shocks enemies twice as often while it flies.",
                    number("Lectro/Ab6/EffectAb6.flight", 4, "e", 2), number("Lectro/Ab6/EffectAb6.flight", 12, "e", 6))])},
            last=("overload", "Overload", "When a move uses 5 static charges, all your moves hit 20% harder for 5 seconds.", static(.2, 5)))]),
    "pyro": dict(name="Pyro", groups=[
        dict(id="wildfire", name="Wildfire", about="For those who never stop burning forward.", gives="sooner", moves={
            1: ("Mega Boost", "flame_megacut", [
                ("rush", "Long Rush", "Mega Boost dashes 11 blocks, not 7.", number("Pyro/Ab1/EffectAb1.executeDash", 7.0, "player", 11.0)),
                ("twice", "Second Wind", "Mega Boost has 2 charges.", charges())]),
            5: ("Fire Combo", "fire_snake", [
                ("quake", "Scorched Ground", "The slam at the end reaches 6.5 blocks, not 4.5.", number("Pyro/Ab5/FireComboStrikes.slam", 4.5, "caster", 6.5)),
                ("warmth", "Warm Blood", "Every hit of the combo heals you for half a heart, up to 3 hearts.", heal(1, 6))]),
            6: ("Fire Wheel", "fire_cutdash", [
                ("blowout", "Blowout", "The wheel's explosion reaches 5.5 blocks, not 3.5.", number("Pyro/Ab6/FireWheel.tickWheel", 3.5, "c", 5.5)),
                ("rolling", "Keep Rolling", "Every hit brings Fire Wheel back half a second sooner, up to 5 seconds.", sooner(.5, 5))])},
            last=("spread", "Spreading Flames", "Every enemy you defeat brings all your moves back 2 seconds sooner, and every move you start makes you faster for 4 seconds.",
                kill("sooner", 2), after("speed", 4))),
        dict(id="ember", name="Ember", about="For those who let the fire grow.", gives="cheaper", moves={
            2: ("Fire Dragon", "fire_wave", [
                ("loyal", "Loyal Dragon", "Your dragon stays 12 seconds, not 8.", number("Pyro/Ab2/Pyro_Ab2.summonDragon", 160, "player", 240)),
                ("roar", "Mighty Roar", "The roar at the end hits 40% harder.", hit(.4, "finaleBlast"))]),
            3: ("Retribution", "fire_counter", [
                ("backdraft", "Backdraft", "The fire you give back hits 35% harder.", hit(.35)),
                ("fuel", "Fuel", "Hitting with Retribution gives you 20 energy.", energy(20, 20))]),
            4: ("Fire Slash", "fire_slash", [
                ("waves", "Tall Flames", "The fire that runs along the ground hits 35% harder.", hit(.35, "hurt")),
                ("again", "Two Blades", "Fire Slash has 2 charges.", charges())]),
            7: ("Fire Serpent", "fire_inferno_rush", [
                ("devour", "Devour", "The serpent hits 30% harder below half of the enemy's health.", hit(.3, when="low")),
                ("phoenix", "Phoenix", "Every hit of the serpent heals you for 1 heart, up to 5 hearts.", heal(2, 10))])},
            last=("inferno", "Inferno", "All your moves hit burning enemies 20% harder.", hit(.2, when="burning")))]),
    "nebu": dict(name="Nebu", groups=[
        dict(id="blades", name="Blades", about="For those who are seen only after the cut.", gives="sooner", moves={
            1: ("Dense Mist Slashes", "mist_cuts", [
                ("cross", "Deep Cross", "The X at the end hits much harder: 5.5 times a normal cut, not 4.", number("Nebu/Ab1/Nebu_Ab1.finalSlash", 4.0, "caster", 5.5)),
                ("twice", "Second Fog", "Dense Mist Slashes has 2 charges.", charges())]),
            3: ("Mist Dance", "mist_fork", [
                ("steps", "Two Steps", "Mist Step (with Shift) has 2 charges.", charges(only="mist_paso")),
                ("rhythm", "Rhythm", "Every hit of the dance brings it back half a second sooner, up to 3 seconds.", sooner(.5, 3))]),
            4: ("Thousand Mist Blades", "mist_nieve_blanca", [
                ("flurry", "Flurry", "The last cut, the one that throws the enemy, hits 40% harder.", hit(.4, "finish")),
                ("thirst", "Thirst", "Every cut heals you for half a heart, up to 4 hearts.", heal(1, 8))])},
            last=("ghost", "Ghost", "Every move you start makes you faster and takes 20% off the damage you get for 3 seconds.", after("speed", 3), after("resistance", 3))),
        dict(id="fog", name="Fog", about="For those who fight where nobody can see.", gives="cheaper", moves={
            2: ("Vanishing Boost", "mist_extrememovement", [
                ("wide", "Thick Fog", "The mist cuts enemies up to 4.5 blocks away, not 3.",
                    number("Nebu/Ab2/EffectAb2.damageNearbyEntities", 3.0, "player", 4.5), number("Nebu/Ab2/EffectAb2.destroyNearbyProjectiles", 3.0, "player", 4.5)),
                ("breath", "Deep Breath", "Vanishing Boost heals you for 3 hearts over 5 seconds.", after("regeneration", 5, 3))]),
            5: ("Mist Echoes", "mist_densa", [
                ("more", "Long Echo", "The echoes repeat 9 of your hits, not 6.", number("Nebu/Ab5/Nebu_Ab5.onAttack", 6, "player", 9), number("Nebu/Ab5/Nebu_Ab5.onServerTick", 6, "c", 9)),
                ("burst", "Bursting Echo", "The explosion of the echoes reaches 4 blocks, not 2.6.", number("Nebu/Ab5/Nebu_Ab5.land", 2.6, "c", 4.0))]),
            6: ("Absolute Mist", "mist_finalcuts", [
                ("execute", "No Way Out", "Absolute Mist hits 30% harder below half of the enemy's health.", hit(.3, when="low")),
                ("calm", "White Calm", "Hitting with Absolute Mist heals you for 4 hearts.", heal(8, 8))])},
            last=("diffuse", "Half Mist", "Below half of your health, all your moves hit 25% harder.", hit(.25, when="hurt")))]),
    "nowy": dict(name="Nowy", groups=[
        dict(id="avalanche", name="Avalanche", about="For those who come down like a mountain.", gives="sooner", moves={
            1: ("Ice Spike", "ice_spike", [
                ("cluster", "Wide Cluster", "The crystals come up in 4.5 blocks, not 3.", number("Nowy/Ab1/EffectAb1.erupt", 3.0, "caster", 4.5)),
                ("twice", "Second Spike", "Ice Spike has 2 charges.", charges())]),
            2: ("Avalanche", "snow_bomb", [
                ("boulder", "Boulder", "The snowball hits 35% harder when it bursts.", hit(.35, "burst")),
                ("sled", "Sled", "The ice slide (with Shift) comes back 40% sooner.", wait(.6, shift=True))]),
            4: ("Snowy Boost", "ice_slide", [
                ("crown", "Great Crown", "The landing reaches 8 blocks, not 6.", number("Nowy/Ab4/EffectAb4.land", 6.0, "caster", 8.0)),
                ("coat", "Snow Coat", "Snowy Boost takes 40% off the damage you get for 5 seconds.", after("resistance", 5, 2))])},
            last=("winter", "Endless Winter", "Every enemy you defeat brings all your moves back 2 seconds sooner, and every move you start makes you faster for 4 seconds.",
                kill("sooner", 2), after("speed", 4))),
        dict(id="glacier", name="Glacier", about="For those who own the ground they freeze.", gives="cheaper", moves={
            3: ("Ice Wall", "ice_wall", [
                ("shards", "Flying Shards", "The wall hits 40% harder when it breaks.", hit(.4, "shatter")),
                ("mason", "Ice Mason", "Ice Wall costs 25% less energy and comes back 20% sooner.", cost(.75), wait(.8))]),
            5: ("Icicle Rain", "ice_ab5", [
                ("hail", "Hailstorm", "Twice as many icicles fall.", number("Nowy/Ab5/EffectAb5.m_6742_", 2, "caster", 1, [1])),
                ("giant", "Giant Icicle", "The giant icicle at the end hits 35% harder.", hit(.35, "burst"))]),
            6: ("Ice Barrage", "ice_spike_storm", [
                ("island", "Great Island", "The giant island at the end hits 30% harder.", hit(.3, "giant shatterGiant")),
                ("frostbite", "Frostbite", "Enemies hit by Ice Barrage hit 20% to 40% weaker for 5 seconds.", foe("weakness", 5))]),
            7: ("Ice Age", "ice_field", [
                ("forest", "Forest of Needles", "The clusters attack twice as often.", number("Nowy/Ab7/EffectAb7.m_6742_", 15, "caster", 8)),
                ("hibernate", "Hibernation", "Every hit of Ice Age heals you for half a heart, up to 5 hearts.", heal(1, 10))])},
            last=("zero", "Absolute Zero", "All your moves hit frozen enemies 20% harder.", hit(.2, when="frozen")))]),
    "darky": dict(name="Darky", groups=[
        dict(id="shade", name="Shade", about="For those who fight beside their own shadow.", gives="sooner", moves={
            2: ("Shadow Arm", "shadow_arm", [
                ("grip", "Cold Grip", "Squeezing the heart hits 40% harder.", hit(.4, "onRightClick")),
                ("keepsake", "Keepsake", "You keep the heart for 20 seconds, not 10.", number("Darky/Ab2_R/EffectShadowHook.giveShadowHeart", 200, "player", 400))]),
            4: ("Dark Shadow", "shadow", [
                ("long", "Long Night", "Your shadow fights for 30 seconds, not 20.", number("Darky/Ab4/Darky_ShadowMode.executeShadowMode", 400, "player", 600)),
                ("feast", "Feast", "Every hit of your shadow heals you for half a heart, up to 6 hearts each time you call it.", heal(1, 12))]),
            5: ("Shadow Bats", "creeper_summon", [
                ("vampires", "Vampires", "The bites heal you twice as much.", number("Darky/Ab5/ShadowBats.bite", .5, "owner", 1.0)),
                ("swarm", "Hungry Swarm", "The swarm bursts after 3 bites, not 5.", number("Darky/Ab5/ShadowBats.hunt", 5, "owner", 3))])},
            last=("harvest", "Soul Harvest", "Every enemy you or your summons defeat heals you for 2 hearts and brings all your moves back 2 seconds sooner.", kill("heal", 4), kill("sooner", 2))),
        dict(id="crown", name="Crown", about="For those who send others to fight.", gives="cheaper", moves={
            1: ("Royal Guards", "summon_skeletons", [
                ("court", "Full Court", "You can keep 6 warriors and 4 archers, not 3 and 2.",
                    number("Darky/Ab1/EffectShadowSummon.makeRoom", 3, "owner", 6), number("Darky/Ab1/EffectShadowSummon.makeRoom", 2, "owner", 4)),
                ("veterans", "Veterans", "Your guards stay 45 seconds, not 30, and hit 20% harder.", number("Darky/Ab1/EffectShadowSummon.spawnShadowSkeleton", 600, "owner", 900), hit(.2))]),
            3: ("Shadow Traps", "shadow_traps", [
                ("graveyard", "Graveyard", "You throw 9 traps, not 6.", number("Darky/Ab3/Darky_Ab3.launch", 6, "caster", 9)),
                ("grasp", "Firm Grasp", "A trap holds its victim for 4 seconds, not 2.5.", number("Darky/Ab3/ShadowTrapData.spring", 50, "owner", 80))]),
            6: ("Deployment", "skeleton_army", [
                ("campaign", "Long Campaign", "The squad stays 23 seconds, not 15.", number("Darky/Ab6_R/EffectSquadSummon.summon", 300, "owner", 460)),
                ("charge", "Sharp Blades", "The squad hits 30% harder.", hit(.3))]),
            7: ("Last Card", "last_breath", [
                ("pact", "Longer Pact", "The Herald stays 30 seconds, not 20.",
                    number("Darky/Ab7/Darky_Ultimate.cast", 400, "player", 600), number("Darky/Ab7/EffectWitherSummon.spawnHerald", 400, "owner", 600)),
                ("wrath", "Wrath", "The Herald hits 25% harder.", hit(.25))])},
            last=("king", "King of Shadows", "Everything you summon hits 20% harder.", hit(.2, when="summon")))]),
    "goddy": dict(name="Goddy", groups=[
        dict(id="wings", name="Wings", about="For those who fall on their enemies from the sky.", gives="sooner", moves={
            1: ("Spear of Judgment", "god_divine_tp", [
                ("impact", "Wide Judgment", "The slam reaches 6 blocks, not 4.", number("Goddy/Ab1/DivineSpearHandler.slam", 4.0, "p", 6.0)),
                ("twice", "Second Spear", "Spear of Judgment has 2 charges.", charges(only="god_divine_tp"))]),
            2: ("Divine Descent", "god_divine_descent", [
                ("fourth", "Fourth Descent", "Divine Descent has 4 uses, not 3.", number("Goddy/Ab2/Goddy_Ab2.cast", 3, "caster", 4), number("Goddy/Ab2/EffectDivineDescent.finish", 3, "e", 4)),
                ("weight", "Weight of Heaven", "The dive hits 30% harder.", hit(.3))]),
            5: ("Seraph Wings", "god_divine_rush", [
                ("dashes", "Long Flight", "You can dash 5 times, not 3.", number("Goddy/Ab5/Goddy_Ab5.cast", 3, "caster", 5)),
                ("plumes", "Burst of Feathers", "The burst of feathers at the end hits 40% harder.", hit(.4, "burst"))])},
            last=("ascension", "Ascension", "Every enemy you defeat brings all your moves back 2 seconds sooner, and every move you start makes you faster for 4 seconds.",
                kill("sooner", 2), after("speed", 4))),
        dict(id="throne", name="Throne", about="For those who judge from above.", gives="cheaper", moves={
            3: ("Gates of Spears", "god_divine_barrage", [
                ("blast", "Bright Lances", "Every spear explodes in 3.5 blocks, not 2.5.", number("Goddy/Ab3/DivineProjectileHandler.explode", 2.5, "owner", 3.5)),
                ("tribute", "Tribute", "Every hit of the gates brings them back half a second sooner, up to 6 seconds.", sooner(.5, 6))]),
            4: ("Divine Spears", "god_divine_spears", [
                ("mark", "Heavy Mark", "The mark a spear leaves hits 40% harder when it explodes.", hit(.4, "createMarkExplosion")),
                ("aegis", "Aegis", "The shield (hold Shift) lasts 10 seconds, not 5.", number("Goddy/Ab4/EffectDivineSpears.handleShieldMode", 100, "player", 200))]),
            6: ("Celestial Choir", "god_divine_chains", [
                ("vigil", "Long Vigil", "The angels stay 23 seconds, not 15.", number("Goddy/Ab6/Goddy_Ab6.cast", 300, "caster", 460)),
                ("hymn", "War Hymn", "The angels hit 30% harder.", hit(.3))]),
            7: ("Hand of God", "god_hand_of_god", [
                ("palm", "Open Palm", "The hand crushes 10 blocks around the spot, not 7.", number("Goddy/ManoDeDios/Goddy_ManoDeDios.impact", 7.0, "player", 10.0)),
                ("awe", "Awe", "Enemies are stunned for 4 seconds, not 2.5.", number("Goddy/ManoDeDios/Goddy_ManoDeDios.impact", 50, "player", 80))])},
            last=("grace", "State of Grace", "Above 80% of your health, all your moves hit 20% harder.", hit(.2, when="healthy")))]),
    "nita": dict(name="Nita", groups=[
        dict(id="comet", name="Comet", about="For those who cross the sky.", gives="sooner", moves={
            2: ("Compressed Galaxy", "nita_galactic_megacut", [
                ("nova", "Great Supernova", "The supernova reaches 7 blocks, not 5.", number("Nita/Ab2_t/EffectAb2.supernova", 5.0, "player", 7.0)),
                ("fist", "Heavy Fist", "The punch itself hits 40% harder.", hit(.4, "punch"))]),
            3: ("Galactic Guard", "nita_galactic_counter", [
                ("timing", "Easy Timing", "You have twice as long, 1 second, for a perfect guard.",
                    number("Nita/Ab3/shift/EffectGalacticCounter.parry", 10, "player", 20), number("Nita/Ab3/shift/EffectGalacticCounter.m_6742_", 10, "player", 20)),
                ("absorb", "Stolen Light", "Striking back with Galactic Guard gives you 25 energy.", energy(25, 25))]),
            6: ("Stellar Dance", "nita_galactic_dash", [
                ("crater", "Crater", "The dive hits everything within 6.5 blocks, not 4.5.", number("Nita/Ab6_t/comet/CometHandler.slam", 4.5, "c", 6.5)),
                ("trail", "Star Trail", "Every hit of the dance brings it back half a second sooner, up to 5 seconds.", sooner(.5, 5))])},
            last=("orbit", "Free Orbit", "Every enemy you defeat brings all your moves back 2 seconds sooner, and every move you start makes you faster for 4 seconds.",
                kill("sooner", 2), after("speed", 4))),
        dict(id="gravity", name="Collapse", about="For those who bend the sky around them.", gives="cheaper", moves={
            1: ("Red", "nita_aka", [
                ("charge", "Quick Charge", "Red charges a third faster.", number("Nita/Ab1/EffectAb1.handleCharging", 30, "player", 20), number("Nita/Ab1/Nita_Ab1.executeAkaRed", 30, "player", 20, [1])),
                ("thrift", "Small Sun", "Red costs 25% less energy and comes back 15% sooner.", cost(.75), wait(.85))]),
            4: ("Zodiac Wheel", "nita_tpvoid", [
                ("stars", "Fixed Stars", "The Twins and the Crab stay half as long again.", number("Nita/Ab4_t/ZodiacEvents.startTwin", 160, "player", 240), number("Nita/Ab4_t/ZodiacEvents.startShell", 140, "player", 210)),
                ("fate", "Kind Fate", "Zodiac Wheel comes back 25% sooner.", wait(.75))]),
            5: ("Blue", "nita_ao", [
                ("pull", "Strong Pull", "Blue pulls enemies in from 9 blocks, not 6.", number("Nita/Ab5_t/EffectAb5.normal", 6.0, "player", 9.0)),
                ("crush", "Crushing Weight", "Blue hits 30% harder when it collapses.", hit(.3, "crush"))]),
            7: ("Void", "nita_celestial_dome", [
                ("final", "Dying Star", "The nova of your seven stars hits 40% harder.", hit(.4, "nova")),
                ("feast", "Starlight", "Every hit of your stars heals you for half a heart, up to 6 hearts.", heal(1, 12))])},
            last=("horizon", "Event Horizon", "All your moves hit slowed enemies 20% harder.", hit(.2, when="slowed")))]),
    "zyra": dict(name="Zyra", groups=[
        dict(id="charge", name="Charge", about="For those who are already in your face.", gives="sooner", moves={
            2: ("Crash Dash", "shockwave_barrage", [
                ("last", "Last Punch", "The last punch hits 3 times as hard as the others, not twice.", number("Zyra/Ab2/EffectAb2_Barrage.finish", 2.0, "player", 3.0, [1])),
                ("tireless", "Tireless", "Every punch brings Crash Dash back half a second sooner, up to 4 seconds.", sooner(.5, 4))]),
            3: ("Brutal Kick", "shockwave_kick", [
                ("reach", "Long Leg", "The kick reaches 3.5 blocks, not 2.", number("Zyra/Ab3/EffectAb3.executeKick", 2.0, "player", 3.5, [0, 1, 2, 3])),
                ("twice", "Other Leg", "Brutal Kick has 2 charges.", charges())]),
            4: ("Shock Waves", "shockwave_aerial", [
                ("wide", "Wide Waves", "The waves explode in 4.5 blocks, not 3.", number("Zyra/Ab4/ShockwaveProjectileManager.explode", 3.0, "owner", 4.5)),
                ("shaken", "Shaken", "Enemies hit by the waves are slowed a lot for 3 seconds.", foe("slowness", 3, 3))])},
            last=("adrenaline", "Adrenaline", "Every enemy you defeat brings all your moves back 2 seconds sooner, and every move you start makes you faster for 4 seconds.",
                kill("sooner", 2), after("speed", 4))),
        dict(id="quake", name="Quake", about="For those who break the ground.", gives="cheaper", moves={
            1: ("Compass Needle", "shockwave_compass", [
                ("steady", "Steady Needle", "Compass Needle lasts 30 seconds, not 20.",
                    number("Zyra/Ab1/Zyra_Ab1.executeDestructiveCompass", 424, "player", 624), number("Zyra/Ab1/EffectAb1.m_6742_", 424, "player", 624), number("Zyra/Ab1/EffectAb1.awaken", 400, "player", 600)),
                ("spirit", "Fighting Spirit", "Every shock wave of your fists that hits heals you for half a heart, up to 6 hearts.", heal(1, 12))]),
            5: ("Terrain Expansion", "shockwave_slam", [
                ("epicenter", "Epicenter", "The first impact hits 35% harder.", hit(.35, "executeMainImpact")),
                ("stone", "Stone Skin", "Terrain Expansion takes 40% off the damage you get for 5 seconds.", after("resistance", 5, 2))]),
            6: ("Barrage", "shockwave_ultimate", [
                ("crater", "Deep Crater", "The final crash into the ground hits 40% harder.", hit(.4, "triggerCraterImpact")),
                ("rush", "Second Life", "Every hit of Barrage heals you for half a heart, up to 5 hearts.", heal(1, 10))])},
            last=("knockout", "Knockout", "When Brutal Kick hits, all your moves hit 25% harder for 5 seconds.", rage(.25, 5, move=3)))]),
    "atsu": dict(name="Atsu", groups=[
        dict(id="weightless", name="Weightless", about="For those who don't need the ground.", gives="sooner", moves={
            1: ("Push / Pull", "gravity_force", [
                ("walls", "Into the Wall", "Enemies you push take 50% more from whatever they crash into.", hit(.5, "GravityImpacts.onServerTick")),
                ("twice", "Back and Forth", "Push / Pull has 2 charges.", charges())]),
            3: ("Gravity Bullets / Swap", "gravity_clap", [
                ("bubble", "Thick Bubbles", "The bubbles hold enemies for 6 seconds, not 4.", number("Atsu/Ab3/EffectAb3_Bullets.impact", 80, "owner", 120)),
                ("swap", "Quick Swap", "Swapping places (with Shift) comes back 40% sooner.", wait(.6, shift=True))]),
            4: ("Gravitational Boost", "gravity_flight", [
                ("dive", "Falling Star", "The dive hits 40% harder.", hit(.4, "slam")),
                ("drift", "Light as Air", "Every enemy you dash through brings it back 1 second sooner, up to 5 seconds.", sooner(1, 5, "dashHits"))])},
            last=("float", "Free Fall", "Every enemy you defeat brings all your moves back 2 seconds sooner, and every move you start makes you faster for 4 seconds.",
                kill("sooner", 2), after("speed", 4))),
        dict(id="mass", name="Mass", about="For those who bring the sky down.", gives="cheaper", moves={
            2: ("Deadly Mark", "gravity_mark", [
                ("collapse", "Collapse", "The mark hits 30% harder when it collapses.", hit(.3, "detonate")),
                ("feed", "Feeding Star", "Every enemy hit by the collapse gives you 10 energy, up to 30.", energy(10, 30, "detonate"))]),
            5: ("Planets", "gravity_singularity", [
                ("supernova", "Supernova", "The big crash hits 30% harder.", hit(.3, "blast")),
                ("quarry", "Light Stones", "Planets costs 30% less energy.", cost(.7))]),
            6: ("Celestial Judgment", "gravity_ultimate", [
                ("shower", "Meteor Shower", "The big meteor is ready again almost twice as fast.",
                    number("Atsu/Ab6/EffectUltimate_Dome.release", 45, "caster", 25), number("Atsu/Ab6/EffectUltimate_Dome.tryShoot", 45, "caster", 25)),
                ("moon", "Full Moon", "The Moon at the end hits 40% harder.", hit(.4, "moonImpact"))])},
            last=("pressure", "Under Pressure", "All your moves hit enemies in the air 20% harder.", hit(.2, when="airborne")))]),
    "vita": dict(name="Vita", groups=[
        dict(id="bloom", name="Bloom", about="For those who keep everyone standing.", gives="sooner", moves={
            2: ("Life Flower / Dragon", "plant_vine_snare", [
                ("nectar", "Sweet Nectar", "The flower heals almost twice as much.",
                    number("Vita/Ab2/LotusHandler.pulse", 2.0, "caster", 3.5), number("Vita/Ab2/LotusHandler.pulse", 4.0, "caster", 7.0), number("Vita/Ab2/LotusHandler.burst", 3.0, "caster", 5.5, [1])),
                ("fangs", "Petal Fangs", "The petal dragon (with Shift) hits 35% harder.", hit(.35, "hitAlong bite tickCoil"))]),
            3: ("Bomb Mushrooms / Ring", "plant_spore_traps", [
                ("spores", "Loaded Spores", "The mushrooms hit 30% harder when they burst.", hit(.3, "podBurst ringBurst")),
                ("compost", "Compost", "Your clouds heal allies twice as much.", number("Vita/Ab3/spore/SporeHandler.cloudPulse", .5, "caster", 1.0, [1]))]),
            5: ("Jade Needles", "plant_bamboo_field", [
                ("grove", "Big Finish", "The last needles reach 4.5 blocks, not 2.8.", number("Vita/Ab5/BambooFieldEventHandler.finale", 2.8, "caster", 4.5)),
                ("rest", "Resting Place", "The bamboo circle (with Shift) heals twice as much.", number("Vita/Ab5/BambooFieldEventHandler.sanctuary", 1.0, "caster", 2.0, [9]))])},
            last=("cycle", "Cycle of Life", "Every enemy you defeat heals you for 2 hearts and brings all your moves back 2 seconds sooner.", kill("heal", 4), kill("sooner", 2))),
        dict(id="thorn", name="Thorn", about="For those who let nature hit back.", gives="cheaper", moves={
            1: ("The Goblin", "plant_goblin", [
                ("hunt", "Good Hunter", "The enemy your goblin hunts takes 15% more damage from all your moves.", hit(.15, when="hunted", move=0)),
                ("stubborn", "Stubborn", "You help your goblin up twice as fast.", number("Vita/Ab1/GoblinEventHandler.tickDowned", 160, "owner", 80))]),
            4: ("Root Fist / Travel", "plant_ally_panda", [
                ("fist", "Heavy Roots", "The last strike, the slam, hits 35% harder.", hit(.35, "slam")),
                ("sap", "Healing Sap", "The slam heals you for 4 hearts, not 2.", number("Vita/Ab4/whip/Plant_ThornWhip.slam", 4.0, "player", 8.0))]),
            6: ("Titan Goblin", "plant_nature_tree", [
                ("giant", "Giant Fists", "The titan hits 25% harder.", hit(.25)),
                ("garden", "Walking Garden", "The titan's flowers and seeds heal twice as much.",
                    number("Vita/Ab6/titan/GoblinTitan.tickFlowers", .5, "owner", 1.0), number("Vita/Ab6/titan/GoblinTitan.seeds", 4.0, "owner", 8.0, [1]))])},
            last=("roots", "Deep Roots", "All your moves hit slowed enemies 20% harder.", hit(.2, when="slowed")))]),
    "sonna": dict(name="Sonna", groups=[
        dict(id="tempo", name="Tempo", about="For those who never miss a beat.", gives="sooner", moves={
            1: ("Rising Scale", "sonna_combo", [
                ("chord", "Loud Chord", "The dive at the end reaches 2 blocks farther.", number("Sonna/Ab1/EffectAb1.slam", 4.5, "player", 6.5), number("Sonna/Ab1/EffectAb1.slam", 5.5, "player", 7.5)),
                ("allegro", "Allegro", "Every hit brings Rising Scale back half a second sooner, up to 4 seconds.", sooner(.5, 4))]),
            3: ("Blade Chain", "sonna_orbs", [
                ("hook", "Barbed Hook", "Blade Chain hits 35% harder.", hit(.35)),
                ("twice", "Second Chain", "Blade Chain has 2 charges.", charges())]),
            5: ("Exit", "sonna_smoke", [
                ("encore", "Encore", "The slash when you come back hits 40% harder.", hit(.4, "reappear")),
                ("curtain", "Long Curtain", "You stay invisible for 5 seconds, not 3.", number("Sonna/Ab5/EffectAb5.start", 60, "player", 100))])},
            last=("presto", "Presto", "Every enemy you defeat brings all your moves back 2 seconds sooner, and every move you start makes you faster for 4 seconds.",
                kill("sooner", 2), after("speed", 4))),
        dict(id="volume", name="Volume", about="For those who play as loud as they can.", gives="cheaper", moves={
            2: ("Counterpoint", "sonna_counter", [
                ("quartet", "Louder Answer", "The explosions after a parry hit 35% harder.", hit(.35, "boom")),
                ("applause", "Applause", "Striking back with Counterpoint gives you 20 energy.", energy(20, 20))]),
            4: ("War Drum", "sonna_burst", [
                ("crescendo", "Crescendo", "The explosion when you let go hits 30% harder.", hit(.3, "crescendo")),
                ("march", "Marching Drum", "War Drum takes 40% off the damage you get for 5 seconds.", after("resistance", 5, 2))]),
            6: ("Firework Moon", "sonna_moon", [
                ("finale", "Hard Landing", "The landing reaches 5.5 blocks, not 3.5.", number("Sonna/Ab6/EffectMoonAb6.land", 3.5, "player", 5.5)),
                ("festival", "Long Festival", "The Festival (with Shift) lasts 18 seconds, not 12.", number("Sonna/Ab6/shit/EffectAb7.start", 240, "player", 360))]),
            7: ("Bomb Whirl", "sonna_ult", [
                ("magnet", "Whirlpool", "The whirl pulls enemies in from 10 blocks, not 7.", number("Sonna/Ab7/EffectAb8.whirl", 7.0, "player", 10.0)),
                ("ovation", "Ovation", "Every hit of the whirl heals you for half a heart, up to 5 hearts.", heal(1, 10))])},
            last=("fortissimo", "Fortissimo", "When Counterpoint strikes back, all your moves hit 25% harder for 6 seconds.", rage(.25, 6, move=2)))]),
    "ope": dict(name="Sizu", groups=[
        dict(id="calm", name="Calm", about="For those who rule everything inside the Sphere.", gives="sooner", moves={
            1: ("Calm Sphere", "ope_room", [
                ("cheap", "Easy Breath", "Calm Sphere costs half the energy.", cost(.5)),
                ("shelter", "Shelter", "Opening the Sphere takes 40% off the damage you get for 6 seconds.", after("resistance", 6, 2))]),
            3: ("Swap", "ope_swap", [
                ("twice", "Double Swap", "Swap has 2 charges.", charges()),
                ("dizzy", "Dizzy", "The swapped enemy stays confused for 3 seconds, not half a second.", number("Ope/Ab3/Ope_Ab3.disorient", 12, "caster", 60))]),
            6: ("Stillness", "ope_compression", [
                ("still", "Longer Silence", "Stillness lasts 4 seconds, not 2.5.", number("Ope/Ab6/Ope_Ab6$Session.<init>", 50, "room", 80)),
                ("echo", "Echo", "What the enemies saved up hits them 25% harder.", hit(.25, "free"))])},
            last=("presence", "Presence of Mind", "Every enemy you defeat brings all your moves back 2 seconds sooner, and every move you start makes you faster for 4 seconds.",
                kill("sooner", 2), after("speed", 4))),
        dict(id="scalpel", name="Scalpel", about="For those who cut once, and well.", gives="cheaper", moves={
            2: ("Tectonic Lift", "ope_tectonic_lift", [
                ("islands", "Archipelago", "You lift 6 islands, not 4.", number("Ope/Ab2/Ope_Ab2.placeIslands", 4, "room", 6)),
                ("weight", "Heavy Ground", "The islands hit 35% harder when you throw or drop them.", hit(.35, "impact"))]),
            4: ("Spatial Cut", "ope_spatial_cut", [
                ("fourth", "Fourth Cut", "You can cut 4 times in a row, not 3.", number("Ope/Ab4/Ope_Ab4.advanceChain", 3, "player", 4, [0, 2])),
                ("clean", "Clean Cut", "Every enemy you cut gives you 5 energy, up to 15 for each cut.", energy(5, 15))]),
            5: ("Silent Hand", "ope_telekinesis", [
                ("grab", "Open Hand", "You can grab 10 enemies or islands, not 6.", number("Ope/Ab5/Ope_Ab5.findTargets", 6, "player", 10)),
                ("throw", "Hard Throw", "Being thrown into something hurts 35% more.", hit(.35))]),
            7: ("Absolute Silence", "ope_absolute_operation", [
                ("finish", "Last Cut", "Absolute Silence hits 30% harder below half of the enemy's health.", hit(.3, when="low")),
                ("recover", "Recovery", "Every hit of Absolute Silence heals you for 1 heart, up to 5 hearts.", heal(2, 10))])},
            last=("distance", "Safe Distance", "All your moves hit enemies more than 8 blocks away 20% harder.", hit(.2, when="far")))]),
    "fryda": dict(name="Fryda", groups=[
        dict(id="motion", name="Motion", about="For those the eye can't follow.", gives="sooner", moves={
            1: ("Frame Step", "fryda_frame_step", [
                ("twice", "Double Step", "Frame Step has 2 charges.", charges()),
                ("kick", "Heavy Kick", "The kick from the air (with Shift) hits 35% harder.", hit(.35, "impact"))]),
            4: ("Tracking Shot", "fryda_afterimage", [
                ("guard", "Long Guard", "The guard (with Shift) lasts 2 seconds, not 1.2.", number("Fryda/Ab4/Fryda_Ab4.castStance", 24, "player", 40)),
                ("replay", "Replay", "Every hit brings Tracking Shot back half a second sooner, up to 4 seconds.", sooner(.5, 4))]),
            5: ("Mach Breaker", "fryda_mach_breaker", [
                ("punch", "Supersonic", "The last punch hits 35% harder.", hit(.35, "slamAll FrydaStep.hit")),
                ("boom", "Sonic Boom", "The shock wave reaches 5.5 blocks, not 3.5.", number("Fryda/Ab5/Fryda_Ab5.boom", 3.5, "p", 5.5))])},
            last=("flicker", "Fast Forward", "Every enemy you defeat brings all your moves back 2 seconds sooner, and every move you start makes you faster for 4 seconds.",
                kill("sooner", 2), after("speed", 4))),
        dict(id="still", name="Still", about="For those who stop the film.", gives="cheaper", moves={
            2: ("24 Frames", "fryda_24_frames", [
                ("final", "Final Frame", "The last hit is worth 4 blows, not 3.", number("Fryda/Ab2/Fryda_Ab2.framesPress", 3.0, "p", 4.0)),
                ("focus", "In Focus", "Every hit gives you 3 energy, up to 18.", energy(3, 18))]),
            3: ("Frame Lock", "fryda_frame_lock", [
                ("shatter", "Hard Lock", "Frame Lock hits 30% harder.", hit(.3)),
                ("weary", "Overexposed", "Enemies hit by Frame Lock are slowed a lot and hit weaker for 5 seconds.", foe("slowness", 5, 3), foe("weakness", 5))]),
            6: ("Moon Palace", "fryda_moon_palace", [
                ("eclipse", "Eclipse", "The end of Moon Palace, when everything breaks, hits 35% harder.", hit(.35, "shatter")),
                ("moonlight", "Moonlight", "Every hit of Moon Palace heals you for 1 heart, up to 5 hearts.", heal(2, 10))])},
            last=("frozen", "Perfect Shot", "When Frame Lock hits, all your moves hit 25% harder for 5 seconds.", rage(.25, 5, move=3)))]),
}
GIVES = {"sooner": ("All your moves come back 5% sooner.", wait(.95)), "cheaper": ("All your moves cost 5% less energy.", cost(.95))}

def upgrades(fruit):
    """Every upgrade of the tree that does something: its id, the number of its move (0: all moves) and its effects."""
    groups = TREES[fruit]["groups"]
    for group in groups:
        yield group["id"], 0, [GIVES[group["gives"]][1]]
        yield group["last"][0], 0, list(group["last"][3:])
        for move, (name, icon, talents) in group["moves"].items():
            for step in (1, 2): yield f"{move}_power_{step}", move, [wait(1 - POWER) if (fruit, move) in QUIET else hit(POWER)]
            for talent in talents: yield talent[0], move, list(talent[3:])

def effects():
    """What FruitTree.java and Tuning.java read."""
    all_effects, numbers = [], []
    for fruit in TREES:
        for id, move, does in upgrades(fruit):
            assert does, (fruit, id)
            for one in does:
                one = {key: value for key, value in one.items() if value is not None} | {"upgrade": f"{fruit}_{id}"}
                if "place" in one: numbers.append(one)
                else: all_effects.append({"move": move} | one)
    return {"trees": list(TREES), "effects": all_effects, "numbers": numbers}

def comes(move, all):
    """How a move is earned, as Growth.java counts it."""
    if move <= 2: return "Yours from the start."
    return f"Comes after {2 * (move - 2)} different bosses" + (", one of them from Act 3." if move == all else ", one of them from Act 2." if move > 4 else ".")

def tree(fruit):
    """The passive, the moves as they are earned, and what points make of each: everything about a fruit is in this one tree."""
    about, keys = TREES[fruit], json.load(open(os.path.dirname(os.path.abspath(__file__)) + "/move_keys.json", encoding="utf-8"))
    groups, count, explained = about["groups"], len(keys["moves"][fruit]), []
    for name, text in keys["passives"][fruit]: explained += [{"translate": name, "color": "yellow"}, "\n", {"translate": text}, "\n"]
    picture = lambda id: PICTURES.format(fruit, id)
    tree = Tree(fruit + "_", PATH * (count - 2) / 2)
    tree.node("seed", about["name"], "spmovesets:fruta_" + fruit, -PATH, 0, about={"text": "", "extra": explained[:-1]}, notes=["Always on."], frame="goal", size=1.4, cost=0)
    moves = sorted(move for group in groups for move in group["moves"].items())
    for group, own in zip(groups, (moves[:FIRST], moves[FIRST:])):
        center, ends = PATH * (own[0][0] + own[-1][0] - 2) / 2, []
        for number, (name, icon, talents) in own:
            x, move, power = PATH * (number - 1), f"move_{number}", f"{number}_power_"
            # FruitTree.java gives it once the move is earned. Nobody has 99 points, so it can't be bought. Only the next move counts as in reach
            tree.node(move, f"{number}. {name}", ICONS.format(icon), x, 0, f"move_{number - 1}" if number > 1 else "seed", about={"translate": keys["moves"][fruit][number - 1]},
                      notes=[comes(number, count)], frame="goal", size=1.35, cost=0, required_points=99)
            stronger = f"{name} comes back {POWER:.0%} sooner." if (fruit, number) in QUIET else f"{name} hits {POWER:.0%} harder."
            for step, y, parent in ((1, 1.3, move), (2, 2.2, power + "1")):
                tree.node(power + str(step), name, picture(power + str(step)), x, y, parent, about=stronger)
            for side, (id, title, text, *_) in enumerate(talents):
                tree.node(id, title, picture(id), x + (LANE if side else -LANE), 3.3, power + "2", about=text, choice=talents[1 - side][1], cost=TALENT_COST, frame="challenge")
                ends.append(id)
            tree.rival(*(t[0] for t in talents))
        tree.node(group["id"], group["name"], picture(group["id"]), center, 4.6, *ends, about=group["about"] + " " + GIVES[group["gives"]][0], frame="goal", size=1.15)
        id, title, text, *_ = group["last"]
        other = next(g for g in groups if g is not group)["last"][1]
        tree.node(id, title, picture(id), center, 5.9, group["id"], about=text, choice=other, cost=LAST_COST, frame="challenge", size=1.35)
    tree.rival(*(g["last"][0] for g in groups))
    return tree

def write_for_jar(resources, source):
    """The effects as a resource, and the mixin that names the classes whose numbers change: a mixin's targets can't come from a file."""
    does = effects()
    os.makedirs(f"{resources}/oathfall_fruits", exist_ok=True)
    with open(f"{resources}/oathfall_fruits/fruit_trees.json", "w") as f: json.dump(does, f, indent=1)
    classes = sorted({"spmovesets.spmovesets.movesets.Elementos." + n["place"].rsplit(".", 1)[0].replace("/", ".") for n in does["numbers"]})
    os.makedirs(f"{source}/oathfall/fruits/mixin", exist_ok=True)
    with open(f"{source}/oathfall/fruits/mixin/TunedMixin.java", "w") as f:
        f.write("package oathfall.fruits.mixin;\n\nimport org.spongepowered.asm.mixin.Mixin;\n\n/** Written by fruit_trees.py. Tuning changes the numbers of these classes. */\n"
                "@Mixin(targets = {" + ", ".join(f'"{c}"' for c in classes) + "}, remap = false)\npublic class TunedMixin {}\n")

if __name__ == "__main__":
    if sys.argv[1:2] == ["--jar"]: write_for_jar(*sys.argv[2:4])
    else:
        for fruit in TREES: print(TREES[fruit]["name"]); tree(fruit).show(BUYABLE)

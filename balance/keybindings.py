"""The pack's keys, in one table. Every action that shares a key with another one is here, or has nothing to share.
usage: keybindings.py <config dir>                 writes defaultoptions/keybindings.txt (for the Default Options mod: new game folders, Reset Keys)
       keybindings.py --jar <keys.txt>             writes the same table for oathfall-fruits, which moves old keys and applies the situations

A row is: action: (key, situation, keys it had in earlier versions).
A situation says when a key works at all, so two actions on one key can never both answer. The names are the constants
of KeyWhen.java; "" is always. Only oathfall-fruits applies them."""
import os,sys

OFF=None
K={
 # --- the fruit, around WASD. The number keys stay moves; FruitKeys gives each number to the hotbar until its move is yours
 "key.spmovesets.charge_energy":("r","WORLD",["g","i"]),
 "key.spmovesets.toggle_fruit":("x","",[]),
 "key.spmovesets.lock_on":("z","",[]),
 "key.spmovesets.dodge":("left.alt","NO_DRAGON",[]),
 "key.spmovesets.menu":("u","WORLD",["backslash"]),
 "key.spmovesets.passive":("v","NO_VILLAGER",[]),
 "key.easy_villagers.pick_up":("v","VILLAGER",[]),
 "keybinds.combatroll.roll":(OFF,"",["r"]),                     # one dodge: the fruit's
 "key.monsterexpansion.roll":(OFF,"",["x","h"]),                # a third one, for everybody
 "key.block_factorys_bosses.dodge_roll":(OFF,"",[]),
 # --- C: the power of what you ride, hold or wear
 "key.saintsdragons.ability_primary":("c","SAINTS",["r"]),      # dragon breath, and the two dragon swords
 "key.monsterexpansion.arborix_jump":("c","ARBORIX",["x","h"]),
 "key.threateningly_mobs.lindworm_attack_control":("c","LINDWORM",[]),
 "keybindings.spell_engine.spell_hotbar_1":("c","WORN_ITEM",["unknown"]),   # the power of a worn relic
 "key.cataclysm.ability":("o","",["x","h"]),                    # a worn Sandstorm in a Bottle
 "iris.keybind.shaderPackSelection":("f8","",["o"]),
 # --- the other dragon keys, only while riding
 "key.saintsdragons.ability_tertiary":("g","DRAGON",[]),
 "key.curios.open.desc":("g","NO_DRAGON",[]),
 "key.saintsdragons.ability_secondary":("h","DRAGON",[]),
 "key.saintsdragons.descend":("left.alt","DRAGON",[]),
 "key.saintsdragons.toggle_melee":("i","SAINTS_MELEE",["x","h"]),
 "key.saintsdragons.flex":(OFF,"",["4"]),
 # --- powers of worn armor: H helmet, Y chest, I boots
 "key.cataclysm.helmet_ability":("h","CATACLYSM_HELMET",["c"]),
 "key.legendary_monsters.helmet_ability":("h","LEGENDARY_HELMET",["c"]),
 "key.cataclysm.chestplate_ability":("y","CATACLYSM_CHEST",[]),
 "key.legendary_monsters.mossy_chestplate_ability":("y","LEGENDARY_CHEST",["r"]),  # also the roar of a ridden Skeloraptor
 "key.cataclysm.boots_ability":("i","CATACLYSM_BOOTS",["v"]),
 "key.legendary_monsters.fiery_boots_ability":("i","LEGENDARY_BOOTS",["x","h"]),
 "key.legendary_monsters.roar_ability":(OFF,"",["r"]),          # the mod never reads it
 "key.deeperdarker.boost":("apostrophe","WARDEN_WINGS",[]),     # wing boosts together
 "key.goblins_tyranny.jump_boost":("apostrophe","NO_WARDEN_WINGS",[]),
 # --- the race
 "key.elementary_races.ability":("n","",[]),
 "key.elementary_races.subrace":("comma","",[]),
 # --- map, camera, party
 "gui.xaero_waypoints_key":("p","",["u"]),
 "gui.xaero_new_waypoint":(OFF,"",[]),
 "gui.xaero_enlarge_map":(OFF,"",[]),
 "gui.xaero_minimap_settings":(OFF,"",["y"]),                   # also in the map's own menu
 "gui.xaero_open_settings":(OFF,"",["right.bracket"]),
 "key.socialInteractions":(OFF,"",["p"]),
 "zume.zoom":("l","",["z","semicolon"]),
 "zume.zoom_in":(OFF,"",["equal"]),                             # the mouse wheel does it while zooming
 "zume.zoom_out":(OFF,"",["minus"]),
 "key.advancements":(OFF,"",["l"]),                             # also in the pause menu
 "key.shouldersurfing.swap_shoulder":("f7","",["u"]),
 "key.shouldersurfing.free_look":(OFF,"",["left.alt"]),
 "key.shouldersurfing.adjust_camera_up":("page.up","WORLD",[]),
 "key.shouldersurfing.adjust_camera_down":("page.down","WORLD",[]),
 "key.pingwheel.ping_location":("grave.accent","",[]),          # the key left of 1
 "key.partyhud.open_screen":("period","",[]),
 # --- the rest
 "key.shouldercats.pickup_shoulder_cat":("left.bracket","WORLD",["c:ALT"]),   # Alt is the dodge
 "key.shouldercats.drop_shoulder_animals":("right.bracket","WORLD",["v:ALT"]),
 "key.sophisticatedcore.transfer_to_storage":("left.bracket","MENU",[]),
 "key.sophisticatedcore.transfer_to_inventory":("right.bracket","MENU",[]),
 "key.chat":("t","WORLD",[]),
 "key.sophisticatedbackpacks.toggle_upgrade_1":(OFF,"",["z:ALT"]),
 "key.sophisticatedbackpacks.toggle_upgrade_2":(OFF,"",["x:ALT"]),
 "key.sophisticatedbackpacks.inventory_interaction":("semicolon","",["c"]),
 "key.monsterexpansion.arborix_call_key":("backslash","",["c"]),
 "key.deeperdarker.transmit":("equal","",["v"]),                 # works from the backpack, so nothing in the hand says when
 "key.aether.invisibility_toggle.desc":("minus","",["v"]),
 "key.easy_villagers.cycle_trades":("c","MENU",[]),
 "key.simplytooltips.cycle_tab":("t","MENU",["g"]),
 "key.simplytooltips.capture_gif":(OFF,"",["h"]),
 "key.saveToolbarActivator":(OFF,"",["c"]),
 "key.loadToolbarActivator":(OFF,"",["x"]),
 "keybindings.spell_engine.bypass_spell_hotbar":(OFF,"",["left.alt"]),
 "iris.keybind.reload":(OFF,"",[]),
 "iris.keybind.toggleShaders":(OFF,"",[]),                      # F8 opens the shader menu
 "key.corpse.death_history":(OFF,"",[]),
 "key.toms_storage.open_terminal":(OFF,"",[]),                  # right-click the terminal instead
 "key.reforged_armors.open_menu":(OFF,"",[]),
 "key.aether.open_accessories.desc":(OFF,"",[]),                # its slots are shown in G now
}

if __name__=="__main__":
    if sys.argv[1]=="--jar":
        with open(sys.argv[2],"w") as f:
            for action,(key,when,old) in K.items():
                f.write(f"{action} {key or 'unknown'} {when or '-'} {','.join(old) or '-'}\n")
    else:
        d=os.path.join(sys.argv[1],"defaultoptions"); os.makedirs(d,exist_ok=True)
        with open(d+"/keybindings.txt","w") as f:
            for action,(key,when,old) in K.items(): f.write(f"key_{action}:key.keyboard.{key or 'unknown'}:NONE\n")
    print(len(K),"keys")

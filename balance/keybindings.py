"""Writes config/defaultoptions/keybindings.txt (read by the Default Options mod).
Only keys that differ from the mods' own defaults are listed. usage: keybindings.py <config dir>"""
import os,sys
K={
 # clashes with the roll and dragon abilities on R; O still opens the shader menu
 "iris.keybind.reload":None,
 "iris.keybind.toggleShaders":None,             # shared K with the skill tree; O opens the shader menu
 "gui.xaero_new_waypoint":None,                 # shared B with the backpack; U opens the waypoint list
 "key.corpse.death_history":None,               # shared U with the waypoint list
 "key.toms_storage.open_terminal":None,          # shared B with the backpack; right-click the terminal instead
 "key.deeperdarker.boost":"apostrophe",         # all wing boosts on one key; was B, the backpack
 "key.goblins_tyranny.jump_boost":"apostrophe",  # goblin jetpack, shared B with the backpack
 "key.pingwheel.ping_location":"grave.accent",  # the key left of 1; its default is a side mouse button
 # Races used G (Curios) and other taken keys; M is the world map
 "key.elementary_races.ability":"n",
 "key.elementary_races.subrace":"comma",
 "key.reforged_armors.open_menu":None,
 "gui.xaero_enlarge_map":None,                  # shared Z with zoom; M opens the full map
 "key.block_factorys_bosses.dodge_roll":None,   # shared Z with zoom; the pack already rolls with R
 "key.shouldercats.pickup_shoulder_cat":"c:ALT",   # Alt+C; its own B is the backpack
 "key.shouldercats.drop_shoulder_animals":"v:ALT", # Alt+V; its own G is Curios
 "key.aether.open_accessories.desc":None,       # its slots are shown in G now, so this screen looks empty
 "key.partyhud.open_screen":"period",           # H is a dragon ability
}
if __name__=="__main__":
    d=os.path.join(sys.argv[1],"defaultoptions"); os.makedirs(d,exist_ok=True)
    with open(d+"/keybindings.txt","w") as f:
        for k,v in K.items():
            key,_,mod=(v or "unknown").partition(":")
            f.write(f"key_{k}:key.keyboard.{key}:{mod or 'NONE'}\n")
    print(len(K),"keys")

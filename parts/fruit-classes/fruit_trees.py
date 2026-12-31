"""The trees of the fruits, one for each. A player sees that of the fruit they have. make_files.py writes them.

Every tree has the same form: a seed, two groups of three moves, and for each move two upgrades that make it hit harder and then a choice
between two talents. Below each group is a last upgrade, and only one of the two can be had. What a talent does and its numbers are in
FruitTree.java and in the mixins of the fruit (LectroClapMixin and so on), so change both. The points are shared out there too."""
from mastery import Tree

BUYABLE, TALENT_COST, LAST_COST = 15, 2, 3
PATH, LANE = 58, 15   # narrower than Weapon and Body: six moves side by side
ICONS = "spmovesets:textures/ui/abilities/{}.png"

# A move is (its number, name, icon, two talents), a talent (id, name, icon, text)
TREES = {
    "lectro": dict(name="Lectro", icon="spmovesets:fruta_lectro", groups=[
        dict(id="flash", name="Flash", icon="feather", about="For those who are gone before the thunder.", gives="All your moves come back 5% sooner.", moves=[
            (1, "Thunder Clap", "thunder_clap", [
                ("double", "Double Clap", "clock", "Thunder Clap has 2 charges."),
                ("chain", "Chain Reaction", "chain", "Thunder Clap jumps to enemies nearby every second use, not every fourth.")]),
            (3, "Ultra-charge", "electric_charge", [
                ("meteor", "Meteor Fall", "fire_charge", "The crash at the end hits 25% harder and reaches 2 blocks farther."),
                ("overrun", "Overrun", "minecart", "Every hit while you run brings Ultra-charge back 1 second sooner, up to 8 seconds.")]),
            (5, "God of Lightning", "spark_mode", [
                ("eternal", "Eternal Storm", "nether_star", "God of Lightning lasts 30 seconds, not 20."),
                ("blinks", "Long Chain", "ender_pearl", "You can chain 5 blinks, not 3.")])],
            last=("twin", "Never Still", "sugar", "Ultra-charge has 2 charges, and every move you start makes you faster for 4 seconds.")),
        dict(id="storm", name="Storm", icon="trident", about="For those who let the thunder do the work.", gives="All your moves cost 5% less energy.", moves=[
            (2, "Spark", "electric_cannon", [
                ("fourth", "Fourth Shot", "crossbow", "Spark has 4 shots, not 3, and costs 25% less energy."),
                ("rings", "Wide Awake", "heart_of_the_sea", "Spark with Shift hits 25% harder and comes back 25% sooner.")]),
            (4, "Absorption", "thunderslash", [
                ("blood", "Blood Current", "redstone", "Absorption heals you twice as much."),
                ("shell", "Thunder Shell", "shield", "Every hit you absorb adds twice as much to the last slash.")]),
            (6, "Electric Orb", "thunderorb", [
                ("critical", "Critical Mass", "tnt", "The explosion of the orb hits 25% harder."),
                ("arcs", "Arc Field", "end_crystal", "The orb shocks enemies twice as often while it flies.")])],
            last=("overload", "Overload", "beacon", "When a move uses 5 static charges, all your moves hit 20% harder for 5 seconds."))]),
}

def tree(fruit):
    about = TREES[fruit]
    groups = about["groups"]
    tree = Tree(fruit + "_", PATH * (sum(len(g["moves"]) for g in groups) - 1) / 2)
    middle = tree.middle
    tree.node("seed", "The Seed of " + about["name"], about["icon"], middle, 0, about="All your moves hit 4% harder.", frame="goal", size=1.25)
    column = 0
    for group in groups:
        center, ends = PATH * (column + 1), []
        tree.node(group["id"], group["name"], group["icon"], center, 1.4, "seed", about=group["about"] + " " + group["gives"], frame="goal", size=1.15)
        for number, name, icon, talents in group["moves"]:
            x, power = PATH * column, f"{number}_power_"
            for step, y, parent in ((1, 2.6, group["id"]), (2, 3.6, power + "1")):
                tree.node(power + str(step), name, ICONS.format(icon), x, y, parent, about=f"{name} hits 8% harder.")
            for side, (id, title, item, text) in enumerate(talents):
                tree.node(id, title, item, x + (LANE if side else -LANE), 4.8, power + "2", about=text, choice=talents[1 - side][1], cost=TALENT_COST, frame="challenge")
                ends.append(id)
            tree.rival(*(t[0] for t in talents))
            column += 1
        id, title, icon, text = group["last"]
        other = next(g for g in groups if g is not group)["last"][1]
        tree.node(id, title, icon, center, 6.4, *ends, about=text, choice=other, cost=LAST_COST, frame="challenge", size=1.35)
    tree.rival(*(g["last"][0] for g in groups))
    return tree

if __name__ == "__main__":
    for fruit in TREES: print(TREES[fruit]["name"]); tree(fruit).show(BUYABLE)

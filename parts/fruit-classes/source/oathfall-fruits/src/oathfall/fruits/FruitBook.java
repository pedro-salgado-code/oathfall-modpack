package oathfall.fruits;

import static spmovesets.spmovesets.movesets.manual.ManualBook.key;
import static spmovesets.spmovesets.movesets.manual.ManualBook.t;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.function.BiFunction;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.items.ItemHandlerHelper;
import spmovesets.spmovesets.Spmovesets;
import spmovesets.spmovesets.entities.boss.spawn.BossTypes;
import spmovesets.spmovesets.movesets.manual.ManualBook;
import spmovesets.spmovesets.movesets.manual.ManualBook.*;
import spmovesets.spmovesets.movesets.meditation.MeditationTrial;
import spmovesets.spmovesets.movesets.progression.FruitAbilityRegistry;

/**
 * The rule book. Pages of the mod that are true in this pack stay (keys, combat, reactions, each fruit's moves, weapons),
 * with their wrong parts taken out; how you get, change and grow a fruit is written here.
 */
public class FruitBook {
  private static final int GOLD = ManualBook.GOLD;
  private static final String GIVEN = "oathfall_fruit_book";
  private static final Map<String, String> KINDS = Map.ofEntries(Map.entry("nowy", "Frost"), Map.entry("pyro", "Fire"),
      Map.entry("lectro", "Lightning"), Map.entry("nebu", "Mist"), Map.entry("zyra", "Brawler"), Map.entry("atsu", "Gravity"),
      Map.entry("ope", "Space surgeon"), Map.entry("sonna", "Rhythm blades"), Map.entry("nita", "Stars"),
      Map.entry("vita", "Nature summoner"), Map.entry("fryda", "Film speedster"), Map.entry("goddy", "Light spears"),
      Map.entry("darky", "Shadow summoner"));

  /** Everyone gets the book once. */
  static void joined(PlayerEvent.PlayerLoggedInEvent event) {
    if (!(event.getEntity() instanceof ServerPlayer player)) return;
    CompoundTag kept = player.getPersistentData().getCompound(Player.PERSISTED_NBT_TAG);
    if (kept.getBoolean(GIVEN)) return;
    kept.putBoolean(GIVEN, true);
    player.getPersistentData().put(Player.PERSISTED_NBT_TAG, kept);
    ItemHandlerHelper.giveItemToPlayer(player, new ItemStack(Spmovesets.MANUAL.get()));
  }

  public static List<Chapter> chapters(List<Chapter> mod, Keys keys) {
    Map<String, Chapter> old = new LinkedHashMap<>();
    mod.forEach(chapter -> old.put(chapter.id(), chapter));
    List<String> fruits = ManualBook.enabledFruits().stream().map(String::toLowerCase).toList();
    List<Chapter> out = new ArrayList<>();
    out.add(start(keys, fruits.size()));
    out.add(old.get("controles"));
    out.add(fruits(old.get("frutas"), fruits));
    fruits.forEach(fruit -> out.add(fruit(old.get(fruit), keys)));
    out.add(old.get("armas"));
    for (Chapter chapter : mod) if (chapter.group().equals(old.get("armas").group()) && !chapter.id().equals("armas")) out.add(weapon(chapter));
    out.add(growth(old.get("progresion"), fruits));
    out.add(change(old.get("progresion")));
    out.add(old.get("energia"));
    out.add(meditation(old.get("meditacion")));
    out.add(old.get("combate"));
    out.add(old.get("reacciones"));
    out.add(artifacts(old.get("artefactos")));
    out.add(old.get("definitivas"));
    out.add(bosses(old.get("jefes")));
    out.add(old.get("grupo"));
    return out;
  }

  private static Chapter start(Keys keys, int fruits) {
    ItemStack book = new ItemStack(Spmovesets.MANUAL.get());
    return new Chapter("inicio", t("spmovesets.manual.chapter.1"), "Start here", "From the altar to your first fight", GOLD, book, List.of(
        new Hero(book, "Your fruit is your class. This book tells you how to get one and make it strong.", List.of(
            new Fact("Fruits", "" + fruits, GOLD), new Fact("Fruit bosses", "" + BossTypes.ALL.size(), GOLD), new Fact("Moves each", "6 or 7", GOLD))),
        new Steps(List.of(
            new Step(new ItemStack(Spmovesets.GACHA_BLOCK_ITEM.get()), "Find the altar",
                "The village where you start has a shrine with a fruit altar at the top. Most other villages have one too. You arrive with 5 altar keys."),
            new Step(new ItemStack(Spmovesets.GACHA_FRUTA_KEY.get()), "Draw your fruits",
                "Right click the altar with a key. Every key gives a fruit, and never one you already carry, so 5 keys show you 5 different fruits."),
            new Step(ManualBook.fruitStack("pyro"), "Eat one",
                "Look up your fruits in this book first. The one you eat is your fruit. Keep the others: eat one whenever you want to change, and your earned moves stay."),
            new Step(new ItemStack(Items.NETHER_STAR), "Fight",
                "Your moves are on " + key(keys.ability(1)) + " to " + key(keys.ability(7)) + ". They cost energy: hold " + key(keys.charge())
                    + " to charge it. " + key(keys.toggle()) + " switches the fruit off, so the number keys pick your hotbar again. A line above the hotbar says how each move works, and your fruit tree (" + key(keys.menu()) + ", then Abilities) explains it in full and makes it stronger."),
            new Step(ManualBook.bowl(MeditationTrial.AGUJA), "Meditate",
                "Your first Resonance Bowl comes from the mission \"Choose your fruit\". Pass its trial to raise your energy level for good."),
            new Step(new ItemStack(Items.WITHER_SKELETON_SKULL), "Beat bosses",
                "Every " + Growth.BOSSES_PER_MOVE + " different bosses give you a new move. From Act 3 on, fruit bosses make your moves stronger."))),
        new Heading("Read on", GOLD),
        new Cards(List.of(
            new Card(ManualBook.fruitStack("nowy"), "The fruits", "What each one does", GOLD, "frutas"),
            new Card(new ItemStack(Items.COMPASS), "Controls", "Every key", GOLD, "controles"),
            new Card(new ItemStack(Items.WITHER_SKELETON_SKULL), "New moves", "How your fruit grows", GOLD, "progresion"),
            new Card(ManualBook.bowl(MeditationTrial.AGUJA), "Meditation", "Raise your energy level", GOLD, "meditacion")))));
  }

  private static Chapter fruits(Chapter old, List<String> fruits) {
    List<Card> cards = fruits.stream().map(fruit -> new Card(ManualBook.fruitStack(fruit), FruitAbilityRegistry.displayName(fruit),
        KINDS.getOrDefault(fruit, ""), ManualBook.fruitColor(fruit), fruit)).toList();
    return new Chapter(old.id(), old.group(), old.title(), "Click one to see its moves", old.accent(), old.icon(), List.of(
        new Paragraph("A fruit gives you an element, a passive power that is always on, and 6 or 7 moves. You have one fruit at a time, and you can change it later."),
        new Cards(cards),
        new Callout(Tone.TIP, "No fruit is rarer than another", "The altar gives all of them equally often.")));
  }

  private static Chapter fruit(Chapter old, Keys keys) {
    String moves = t("spmovesets.manual.fruit.7"), how = t("spmovesets.manual.fruit.17");
    return edit(old, (section, block) -> {
      if (section.equals(how)) return null;
      if (block instanceof Hero hero) return new Hero(hero.stack(), hero.tagline(), hero.facts().stream()
          .filter(fact -> !fact.label().equals(t("spmovesets.manual.fruit.2")) && !fact.label().equals(t("spmovesets.manual.fruit.3"))).toList());
      if (section.equals(moves) && block instanceof Paragraph)
        return new Paragraph("Every move and how to use it. Your fruit tree (" + key(keys.menu()) + ", then Abilities) says the same, and there you make them stronger. You start with the first " + Growth.START_MOVES + ", and the others come as you beat different bosses.");
      if (section.equals(moves) && block instanceof Entries list) {
        List<Entry> rows = new ArrayList<>();
        for (Entry entry : list.entries()) {
          rows.add(new Entry(entry.iconPath(), entry.stack(), entry.name(), Growth.how(rows.size() + 1, list.entries().size()),
              entry.description(), entry.color()));
        }
        return new Entries(rows);
      }
      return block;
    });
  }

  private static Chapter weapon(Chapter old) {
    return edit(old, (section, block) -> {
      if (!section.equals(t("spmovesets.manual.weapons.get"))) return block;
      if (block instanceof ItemRow) return null;
      if (!(block instanceof Bullets list)) return block;
      List<String> lines = new ArrayList<>(List.of("It is yours when your fruit has all its moves."));
      lines.addAll(list.lines());
      return new Bullets(lines);
    });
  }

  private static Chapter growth(Chapter old, List<String> fruits) {
    List<List<String>> rows = new ArrayList<>();
    for (int move = Growth.START_MOVES; move <= 7; move++) rows.add(List.of("" + move, Growth.how(move, 7)));
    List<String> short6 = fruits.stream().filter(fruit -> FruitAbilityRegistry.maxTier(fruit) == 6).map(ManualBook::fruitShort).toList();
    return new Chapter(old.id(), old.group(), "New moves", "How your fruit grows", old.accent(), new ItemStack(Items.WITHER_SKELETON_SKULL), List.of(
        new Paragraph("In Acts 1 to 3 you earn your moves. From Act 3 to Act 6 they grow stronger."),
        new Heading("Acts 1 to 3: new moves", GOLD),
        new Paragraph("You start with " + Growth.START_MOVES + " moves. Every " + Growth.BOSSES_PER_MOVE + " different bosses you beat give you the next one by themselves, and a point for your fruit tree, up to " + Growth.MOST_POINTS + "."),
        new Bullets(List.of(
            "Act bosses and fruit bosses both count. Beating the same kind twice counts once.",
            "Everyone near the boss when it dies gets the credit.",
            "Act 1 takes you to " + Growth.ACT_1_MOVES + " moves. The last move waits for a boss of Act " + Growth.LAST_MOVE_ACT + ".",
            "The bosses you have beaten stay counted when you change your fruit.")),
        new Table(List.of("Move", "What it takes"), rows, 0),
        new Paragraph("These fruits have 6 moves, so their sixth is the last one: " + String.join(", ", short6) + "."),
        new Callout(Tone.TIP, "A complete fruit", "With its last move, your fruit also gives you its own weapon."),
        new Heading("Acts 3 to 6: awakened moves", GOLD),
        new Paragraph("Every new fruit boss from Act 3 on awakens one of your moves, starting with the first. When all have awakened, a second round begins."),
        new Bullets(List.of(
            "An awakened move comes back " + sooner(0) + "% sooner, and " + sooner(1) + "% sooner after its second time.",
            "Every awakening also makes all your moves hit " + Math.round(OathfallFruits.settings().awakenedPower * 100) + "% harder.",
            "Gold gems in the move column show how often a move has awakened.",
            "Awakenings stay when you change your fruit.")),
        new Heading("What else makes you stronger", GOLD),
        new Bullets(List.of(
            "Gear: your moves hit harder with a better weapon in your hand. Its tooltip says how much.",
            "Skill trees (K): one of your fruit, and one for Weapon and Body. Where a branch forks, taking one side closes the other. Your points go to them in turn. An Orb of Oblivion gives them back.",
            "Energy level: meditation makes energy leak less and charge faster.",
            "Runes: up to 3 that change how your fruit works."))));
  }

  private static long sooner(int level) {
    return Math.round((1 - OathfallFruits.settings().awakenedWait[level]) * 100);
  }

  private static Chapter change(Chapter old) {
    return new Chapter("cambiar", old.group(), "Changing your fruit", "New fruit, same strength", old.accent(), new ItemStack(Spmovesets.GACHA_FRUTA_KEY.get()), List.of(
        new Steps(List.of(
            new Step(new ItemStack(Spmovesets.GACHA_FRUTA_KEY.get()), "Get altar keys",
                "The Oath Market in your mission book sells them. The chest in a village shrine has a few, and other chests hold one now and then."),
            new Step(new ItemStack(Spmovesets.GACHA_BLOCK_ITEM.get()), "Draw at any altar", "You never draw the fruit you have or one you carry."),
            new Step(ManualBook.fruitStack("nowy"), "Eat the new one", "It takes the place of your old fruit, which is used up. Fruits you kept from earlier work too, without an altar."))),
        new Callout(Tone.TIP, "One exact fruit", "The Oath Market also sells the Fruit of Rebirth. It costs more than altar keys, and you choose which of the fruits you get."),
        new Callout(Tone.INFO, "What you keep", "Your number of moves, your awakenings, your energy level, your runes and your skill points. The tree of your old fruit waits as you left it.")));
  }

  private static Chapter meditation(Chapter old) {
    return edit(old, (section, block) -> {
      if (block instanceof Callout note && note.title().equals(t("spmovesets.manual.meditation.11")))
        return new Callout(Tone.INFO, "You can always try again", "A failed trial costs nothing. The bowl is only used up when you pass.");
      if (section.equals(t("spmovesets.manual.get.bowls")) && block instanceof Bullets) return new Bullets(List.of(
          "Level 1: the mission \"Choose your fruit\".",
          "Level 2: the Sunbird, in Act 1.",
          "Level 3: Frostmaw, the end of Act 1.",
          "Level 4: Ashlord, the end of Act 2.",
          "You can also craft them. Your recipe list shows how."));
      return block;
    });
  }

  private static Chapter artifacts(Chapter old) {
    return edit(old, (section, block) -> section.equals(t("spmovesets.manual.get.artifacts")) && block instanceof Bullets
        ? new Bullets(List.of("Your first win over each fruit boss gives you one you never had. Runes that suit your fruit come first.",
            "Once you had all of them, a first win gives you altar keys.")) : block);
  }

  private static Chapter bosses(Chapter old) {
    Chapter titled = new Chapter(old.id(), old.group(), old.title(), "How they fight and where they are", old.accent(), old.icon(), old.blocks());
    return edit(titled, (section, block) -> {
      if (section.isEmpty() && block instanceof Paragraph)
        return new Paragraph("Fruit bosses are huge creatures with their own attacks and two phases. The Fruit Bosses tab in your mission book lists them by act.");
      if (section.equals(t("spmovesets.manual.bosses.2")) && block instanceof Bullets list) {
        List<String> lines = new ArrayList<>(list.lines());
        lines.set(3, "Your first win over each one gives you a rune. It counts for your next move, and from Act 3 on it awakens one.");
        return new Bullets(lines);
      }
      if (block instanceof Callout) return new Callout(Tone.INFO, "Where they are",
          "Each one waits in its own arena, and four of them behind a portal. The missions point your compass there. A beaten arena stays empty, "
              + "so look for another one if a friend still needs that boss.");
      return block;
    });
  }

  /** The chapter with every block passed through a rule that also gets the heading above it. A rule that returns null takes the block out. */
  private static Chapter edit(Chapter old, BiFunction<String, Block, Block> rule) {
    List<Block> blocks = new ArrayList<>();
    String section = "";
    for (Block block : old.blocks()) {
      if (block instanceof Heading heading) section = heading.text();
      Block next = rule.apply(section, block);
      if (next != null) blocks.add(next);
    }
    return new Chapter(old.id(), old.group(), old.title(), old.subtitle(), old.accent(), old.icon(), blocks);
  }
}

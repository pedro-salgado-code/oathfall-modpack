package oathfall.fruits;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Optional;
import net.minecraft.advancements.Advancement;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructurePiece;
import net.minecraft.world.level.storage.loot.LootPool;
import net.minecraft.world.level.storage.loot.entries.LootItem;
import net.minecraft.world.level.storage.loot.predicates.LootItemRandomChanceCondition;
import net.minecraft.world.level.storage.loot.providers.number.ConstantValue;
import net.minecraftforge.event.LootTableLoadEvent;
import spmovesets.spmovesets.Gacha.GachaFruits;
import spmovesets.spmovesets.Spmovesets;
import spmovesets.spmovesets.items.FruitItem;
import spmovesets.spmovesets.survival.world.santuario.SantuarioPlacement;
import spmovesets.spmovesets.survival.world.santuario.SantuarioTipo;

/** The altar is where a fruit is chosen and changed: a key draws one, eating one keeps it. */
public class Altar {
  private static String id(int index) {
    return GachaFruits.get(index).codename().toLowerCase(Locale.ROOT);
  }

  /** Whether this is the fruit the player has now. */
  public static boolean has(ServerPlayer player, String fruit) {
    Advancement own = player.server.getAdvancements().getAdvancement(new ResourceLocation("spmovesets", fruit));
    return own != null && player.getAdvancements().getOrStartProgress(own).isDone();
  }

  /** A fruit at random, each as likely, but never the player's own or one they carry. So five keys show five fruits. */
  public static int draw(ServerPlayer player) {
    List<Integer> all = new ArrayList<>(), fresh = new ArrayList<>();
    for (int i = 0; i < GachaFruits.count(); i++) {
      if (has(player, id(i))) continue;
      all.add(i);
      if (!player.getInventory().contains(GachaFruits.stack(i))) fresh.add(i);
    }
    List<Integer> from = fresh.isEmpty() ? all : fresh;
    return from.get(player.getRandom().nextInt(from.size()));
  }

  /** The choice is made: the other fruits the player carries are gone. */
  public static void wither(ServerPlayer player) {
    Inventory bag = player.getInventory();
    ItemStack eaten = player.getUseItem();
    int gone = 0;
    for (int i = 0; i < bag.getContainerSize(); i++) {
      ItemStack stack = bag.getItem(i);
      if (stack == eaten || !(stack.getItem() instanceof FruitItem)) continue;
      bag.setItem(i, ItemStack.EMPTY);
      gone++;
    }
    if (gone > 0) player.sendSystemMessage(Component.literal(gone == 1 ? "The other fruit you carried withers." : "The other " + gone + " fruits you carried wither."));
  }

  static void keysInChests(LootTableLoadEvent event) {
    if (!event.getName().getPath().contains("chest")) return;
    event.getTable().addPool(LootPool.lootPool().name("oathfall_altar_key").setRolls(ConstantValue.exactly(1))
        .when(LootItemRandomChanceCondition.randomChance((float) OathfallFruits.settings().altarKeyChance))
        .add(LootItem.lootTableItem(Spmovesets.GACHA_FRUTA_KEY.get())).build());
  }

  /** The mod only knows the five vanilla villages. Most villages here are ChoiceTheorem's, so they get the shrine too. */
  public static Structure.GenerationStub withShrine(Structure village, Structure.GenerationContext context, Structure.GenerationStub town) {
    ResourceLocation id = context.registryAccess().registryOrThrow(Registries.STRUCTURE).getKey(village);
    if (id == null || !id.getNamespace().equals("ctov") || !id.getPath().contains("village_") || id.getPath().endsWith("underground")) return town;
    return new Structure.GenerationStub(town.position(), builder -> {
      List<StructurePiece> pieces = town.getPiecesBuilder().build().pieces();
      pieces.forEach(builder::addPiece);
      SantuarioPlacement.find(context, town.position(), pieces, kind(id.getPath())).ifPresent(builder::addPiece);
    });
  }

  private static SantuarioTipo kind(String village) {
    if (village.contains("desert") || village.contains("beach")) return SantuarioTipo.DESERT;
    if (village.contains("savanna") || village.contains("mesa")) return SantuarioTipo.SAVANNA;
    if (village.contains("snowy") || village.contains("christmas") || village.contains("alpine")) return SantuarioTipo.SNOWY;
    if (village.contains("taiga") || village.contains("mountain") || village.contains("dark_forest")) return SantuarioTipo.TAIGA;
    return SantuarioTipo.PLAINS;
  }
}

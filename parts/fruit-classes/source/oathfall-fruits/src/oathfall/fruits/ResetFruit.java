package oathfall.fruits;

import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.storage.loot.LootPool;
import net.minecraft.world.level.storage.loot.entries.LootItem;
import net.minecraft.world.level.storage.loot.predicates.LootItemRandomChanceCondition;
import net.minecraft.world.level.storage.loot.providers.number.ConstantValue;
import net.minecraftforge.event.LootTableLoadEvent;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;
import spmovesets.spmovesets.Spmovesets;

/** Lets a player give up their fruit and choose again from the menu. Only an operator hands it out: in play, the village altars swap fruits. */
public class ResetFruit extends Item {
  private static final DeferredRegister<Item> ITEMS = DeferredRegister.create(ForgeRegistries.ITEMS, "oathfall_fruits");
  private static final RegistryObject<Item> ITEM =
      ITEMS.register("reset_fruit", () -> new ResetFruit(new Item.Properties().stacksTo(16).rarity(Rarity.EPIC)));

  private ResetFruit(Properties properties) {
    super(properties);
  }

  static void register(IEventBus bus) {
    ITEMS.register(bus);
  }

  static void intoChests(LootTableLoadEvent event) {
    if (!event.getName().getPath().contains("chest")) return;
    event.getTable().addPool(LootPool.lootPool().name("oathfall_altar_key").setRolls(ConstantValue.exactly(1))
        .when(LootItemRandomChanceCondition.randomChance((float) OathfallFruits.settings().altarKeyChance))
        .add(LootItem.lootTableItem(Spmovesets.GACHA_FRUTA_KEY.get())).build());
  }

  @Override
  public InteractionResultHolder<ItemStack> use(Level level, Player user, InteractionHand hand) {
    ItemStack stack = user.getItemInHand(hand);
    if (user instanceof ServerPlayer player) {
      if (FruitMenu.chosen(player)) {
        // the script that owns the fruit takes it away
        player.server.getCommands().performPrefixedCommand(
            player.createCommandSourceStack().withPermission(2).withSuppressedOutput(), "fruit reset");
        if (FruitMenu.chosen(player)) return InteractionResultHolder.fail(stack);
        if (!player.getAbilities().instabuild) stack.shrink(1);
        level.playSound(null, player.blockPosition(), SoundEvents.TOTEM_USE, SoundSource.PLAYERS, 0.6f, 1.4f);
      }
      FruitMenu.send(player);
    }
    return InteractionResultHolder.sidedSuccess(stack, level.isClientSide);
  }

  @Override
  public void appendHoverText(ItemStack stack, Level level, List<Component> lines, TooltipFlag flag) {
    lines.add(Component.literal("Right click to give up your fruit and choose again.").withStyle(ChatFormatting.GRAY));
    lines.add(Component.literal("The moves you earned stay.").withStyle(ChatFormatting.GRAY));
  }
}

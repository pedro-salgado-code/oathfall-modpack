package oathfall.fruits;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Supplier;
import net.minecraft.advancements.Advancement;
import net.minecraft.advancements.DisplayInfo;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.fml.DistExecutor;
import net.minecraftforge.network.NetworkDirection;
import net.minecraftforge.network.NetworkEvent;
import net.minecraftforge.network.NetworkRegistry;
import net.minecraftforge.network.PacketDistributor;
import net.minecraftforge.network.simple.SimpleChannel;

/**
 * The server's half of the choice menu. It opens by itself for a player without a fruit, and again on its key.
 * The choice itself is the /fruit choose command of oathfall_fruits.js, which the menu sends.
 */
public class FruitMenu {
  /** The thirteen, as in oathfall_fruits.js: id, what it is, how many moves. */
  private static final String[][] FRUITS = {
    {"nowy", "Frost", "7"}, {"pyro", "Fire", "7"}, {"lectro", "Lightning", "6"}, {"nebu", "Mist", "6"},
    {"zyra", "Brawler", "6"}, {"atsu", "Gravity", "6"}, {"ope", "Space surgeon", "7"}, {"sonna", "Rhythm blades", "7"},
    {"nita", "Stars", "7"}, {"vita", "Nature summoner", "6"}, {"fryda", "Film speedster", "6"},
    {"goddy", "Light spears", "7"}, {"darky", "Shadow summoner", "7"},
  };

  public record Move(Component name, Component text) {}

  public record Fruit(String id, String kind, ItemStack icon, Component name, List<Move> moves) {}

  /** Client to server: may I see the menu? */
  public record Ask() {}

  /** Server to client: show it. */
  public record Open(List<Fruit> fruits) {}

  public static final SimpleChannel CHANNEL = NetworkRegistry.newSimpleChannel(
      new ResourceLocation("oathfall_fruits", "menu"), () -> "1", "1"::equals, "1"::equals);

  static void register() {
    CHANNEL.registerMessage(0, Ask.class, (message, buffer) -> {}, buffer -> new Ask(), FruitMenu::asked,
        java.util.Optional.of(NetworkDirection.PLAY_TO_SERVER));
    CHANNEL.registerMessage(1, Open.class, FruitMenu::write, FruitMenu::read, FruitMenu::opened,
        java.util.Optional.of(NetworkDirection.PLAY_TO_CLIENT));
  }

  static void joined(PlayerEvent.PlayerLoggedInEvent event) {
    if (event.getEntity() instanceof ServerPlayer player && !chosen(player)) send(player);
  }

  private static void asked(Ask message, Supplier<NetworkEvent.Context> context) {
    ServerPlayer player = context.get().getSender();
    context.get().enqueueWork(() -> {
      if (!chosen(player)) send(player);
      else player.displayClientMessage(Component.literal("You already have your fruit."), true);
    });
    context.get().setPacketHandled(true);
  }

  private static void opened(Open message, Supplier<NetworkEvent.Context> context) {
    context.get().enqueueWork(() -> DistExecutor.unsafeRunWhenOn(Dist.CLIENT, () -> () -> FruitScreen.offer(message.fruits())));
    context.get().setPacketHandled(true);
  }

  private static Advancement advancement(ServerPlayer player, String id) {
    return player.server.getAdvancements().getAdvancement(new ResourceLocation(id));
  }

  private static boolean chosen(ServerPlayer player) {
    Advancement done = advancement(player, "oathfall:fruit_chosen");
    return done == null || player.getAdvancements().getOrStartProgress(done).isDone();
  }

  /** Names, icons and move texts come from the mod's own advancements. */
  private static void send(ServerPlayer player) {
    List<Fruit> fruits = new ArrayList<>();
    for (String[] fruit : FRUITS) {
      Advancement own = advancement(player, "spmovesets:" + fruit[0]);
      if (own == null || own.getDisplay() == null) continue;
      List<Move> moves = new ArrayList<>();
      for (int i = 1; i <= Integer.parseInt(fruit[2]); i++) {
        Advancement move = advancement(player, "spmovesets:" + fruit[0] + "_ab" + i);
        DisplayInfo shown = move == null ? null : move.getDisplay();
        if (shown != null) moves.add(new Move(shown.getTitle(), shown.getDescription()));
      }
      fruits.add(new Fruit(fruit[0], fruit[1], own.getDisplay().getIcon(), own.getDisplay().getTitle(), moves));
    }
    CHANNEL.send(PacketDistributor.PLAYER.with(() -> player), new Open(fruits));
  }

  private static void write(Open message, FriendlyByteBuf buffer) {
    buffer.writeCollection(message.fruits(), (out, fruit) -> {
      out.writeUtf(fruit.id());
      out.writeUtf(fruit.kind());
      out.writeItem(fruit.icon());
      out.writeComponent(fruit.name());
      out.writeCollection(fruit.moves(), (o, move) -> {
        o.writeComponent(move.name());
        o.writeComponent(move.text());
      });
    });
  }

  private static Open read(FriendlyByteBuf buffer) {
    return new Open(buffer.readList(in -> new Fruit(in.readUtf(), in.readUtf(), in.readItem(), in.readComponent(),
        in.readList(i -> new Move(i.readComponent(), i.readComponent())))));
  }
}

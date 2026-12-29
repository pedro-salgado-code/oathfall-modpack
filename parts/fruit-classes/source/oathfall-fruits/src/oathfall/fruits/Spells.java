package oathfall.fruits;

import java.util.List;
import java.util.function.Predicate;
import net.minecraft.core.Holder;
import net.minecraft.core.Registry;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.spell_engine.api.spell.Spell;
import net.spell_engine.api.spell.container.SpellContainer;
import net.spell_engine.api.spell.registry.SpellRegistry;
import net.spell_engine.internals.SpellTriggers;

/** Which Spell Engine powers stay: what works by itself (relics, legendary weapons, sets) and what a relic does when used. Class spells go. */
public final class Spells {
  private static final ResourceKey<Spell> MOVE = ResourceKey.create(SpellRegistry.KEY, new ResourceLocation("oathfall_fruits", "fruit_move"));

  private static boolean relic(Holder<Spell> spell) {
    return spell.unwrapKey().filter(key -> key.location().getNamespace().equals("relics_rpgs")).isPresent();
  }

  private static List<String> idsOf(SpellContainer container, Level level, Predicate<Holder<Spell>> keep) {
    Registry<Spell> all = SpellRegistry.from(level);
    return container.spell_ids().stream()
        .filter(id -> all.getHolder(ResourceKey.create(SpellRegistry.KEY, new ResourceLocation(id))).filter(keep).isPresent()).toList();
  }

  /** The powers of an item that still do something. */
  public static SpellContainer working(SpellContainer container, Level level) {
    return plain(SpellContainer.ContentType.NONE, idsOf(container, level, spell -> relic(spell) || spell.value().type == Spell.Type.PASSIVE));
  }

  /** What the player can use from the relics they wear, whatever they hold. */
  public static SpellContainer usable(List<SpellContainer> worn, Level level) {
    return plain(SpellContainer.ContentType.ANY, worn.stream()
        .flatMap(container -> idsOf(container, level, spell -> relic(spell) && spell.value().type == Spell.Type.ACTIVE).stream()).distinct().toList());
  }

  private static SpellContainer plain(SpellContainer.ContentType access, List<String> ids) {
    return new SpellContainer(access, "", "", "", 0, ids, 0);
  }

  public static List<Holder<Spell>> of(SpellContainer container, Level level) {
    Registry<Spell> all = SpellRegistry.from(level);
    return container.spell_ids().stream().<Holder<Spell>>map(id -> all.getHolderOrThrow(ResourceKey.create(SpellRegistry.KEY, new ResourceLocation(id)))).toList();
  }

  /** What says "on spell hit" listens to the hits of fruit moves. */
  static void fruitHit(Player player, Entity target) {
    SpellRegistry.from(player.level()).getHolder(MOVE).ifPresent(move -> {
      SpellTriggers.onSpellImpactAny(player, target, target, move);
      SpellTriggers.onSpellImpactSpecific(player, target, move, move.value().impacts.get(0), false, Spell.Trigger.Stage.POST);
    });
  }
}

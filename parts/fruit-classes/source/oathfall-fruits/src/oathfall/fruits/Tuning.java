package oathfall.fruits;

import com.google.gson.Gson;
import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import org.objectweb.asm.Opcodes;
import org.objectweb.asm.tree.AbstractInsnNode;
import org.objectweb.asm.tree.ClassNode;
import org.objectweb.asm.tree.InsnList;
import org.objectweb.asm.tree.IntInsnNode;
import org.objectweb.asm.tree.LdcInsnNode;
import org.objectweb.asm.tree.LocalVariableNode;
import org.objectweb.asm.tree.MethodInsnNode;
import org.objectweb.asm.tree.MethodNode;
import org.objectweb.asm.tree.VarInsnNode;
import org.spongepowered.asm.mixin.extensibility.IMixinConfigPlugin;
import org.spongepowered.asm.mixin.extensibility.IMixinInfo;

/**
 * Changes numbers in the mod's moves for players with the right upgrade. The compiler wrote those numbers into the code where they are
 * used, so each one becomes a question to FruitTree.tuned: this number, or the better one? Which numbers is in fruit_trees.py. Runs while
 * the game loads its classes, so it must not touch any game class.
 */
public final class Tuning implements IMixinConfigPlugin {
  private static final String MOVES = "spmovesets.spmovesets.movesets.Elementos.";

  /** `which` picks some of the places where the method uses the number, counted from 0. Without it all of them change. */
  private record Number(String place, String was, String who, String to, List<Integer> which, String upgrade) {
    String method() {
      return place.substring(place.lastIndexOf('.') + 1);
    }

    String owner() {
      return MOVES + place.substring(0, place.lastIndexOf('.')).replace('/', '.');
    }
  }

  private record Table(List<Number> numbers) {}

  private static final List<Number> NUMBERS = read();

  private static List<Number> read() {
    try (var in = new InputStreamReader(Tuning.class.getResourceAsStream("/oathfall_fruits/fruit_trees.json"), StandardCharsets.UTF_8)) {
      return new Gson().fromJson(in, Table.class).numbers;
    } catch (IOException e) {
      throw new IllegalStateException(e);
    }
  }

  @Override
  public void preApply(String target, ClassNode type, String mixin, IMixinInfo info) {
    if (mixin.endsWith(".TunedMixin")) tune(target, type);
  }

  static void tune(String target, ClassNode type) {
    // find every place first: a changed number must not be found again by the next line of the table
    List<Runnable> changes = new ArrayList<>();
    for (Number number : NUMBERS) {
      if (!number.owner().equals(target)) continue;
      int changed = 0;
      for (MethodNode method : type.methods) {
        if (!method.name.equals(number.method())) continue;
        int seen = 0;
        for (AbstractInsnNode code : method.instructions) {
          Object value = value(code);
          if (value == null || !value.toString().equals(number.was)) continue;
          if (number.which != null && !number.which.contains(seen++)) continue;
          int who = local(method, code, number);
          changes.add(() -> change(method, code, value, who, number));
          changed++;
        }
      }
      if (changed == 0 || number.which != null && changed != number.which.size()) throw new IllegalStateException("The mod's code is different: " + number);
    }
    changes.forEach(Runnable::run);
  }

  private static Object value(AbstractInsnNode code) {
    int op = code.getOpcode();
    if (op >= Opcodes.ICONST_M1 && op <= Opcodes.ICONST_5) return op - Opcodes.ICONST_0;
    if (op == Opcodes.LCONST_0 || op == Opcodes.LCONST_1) return (long) (op - Opcodes.LCONST_0);
    if (op >= Opcodes.FCONST_0 && op <= Opcodes.FCONST_2) return (float) (op - Opcodes.FCONST_0);
    if (op == Opcodes.DCONST_0 || op == Opcodes.DCONST_1) return (double) (op - Opcodes.DCONST_0);
    if (op == Opcodes.BIPUSH || op == Opcodes.SIPUSH) return ((IntInsnNode) code).operand;
    return code instanceof LdcInsnNode ldc && ldc.cst instanceof java.lang.Number ? ldc.cst : null;
  }

  private static int local(MethodNode method, AbstractInsnNode code, Number number) {
    int at = method.instructions.indexOf(code);
    for (LocalVariableNode local : method.localVariables)
      if (local.name.equals(number.who) && local.desc.startsWith("L") && method.instructions.indexOf(local.start) <= at + 1 && at < method.instructions.indexOf(local.end))
        return local.index;
    throw new IllegalStateException("The mod's code has no such player: " + number);
  }

  private static void change(MethodNode method, AbstractInsnNode code, Object value, int who, Number number) {
    Object better;
    String type;
    if (value instanceof Integer) { better = Integer.valueOf(number.to); type = "I"; }
    else if (value instanceof Long) { better = Long.valueOf(number.to); type = "J"; }
    else if (value instanceof Float) { better = Float.valueOf(number.to); type = "F"; }
    else { better = Double.valueOf(number.to); type = "D"; }
    InsnList question = new InsnList();
    question.add(new VarInsnNode(Opcodes.ALOAD, who));
    question.add(new LdcInsnNode(number.upgrade));
    question.add(new LdcInsnNode(better));
    question.add(new MethodInsnNode(Opcodes.INVOKESTATIC, "oathfall/fruits/FruitTree", "tuned", "(" + type + "Ljava/lang/Object;Ljava/lang/String;" + type + ")" + type));
    method.instructions.insert(code, question);
    method.maxStack += 6;
  }

  @Override public void onLoad(String mixinPackage) {}
  @Override public String getRefMapperConfig() { return null; }
  @Override public boolean shouldApplyMixin(String target, String mixin) { return true; }
  @Override public void acceptTargets(Set<String> mine, Set<String> others) {}
  @Override public List<String> getMixins() { return null; }
  @Override public void postApply(String target, ClassNode type, String mixin, IMixinInfo info) {}
}

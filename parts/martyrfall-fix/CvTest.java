package cvtest;

import net.minecraft.commands.Commands;
import net.minecraft.commands.arguments.EntityArgument;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.RegisterCommandsEvent;
import net.minecraftforge.fml.common.Mod;

@Mod("cvtest")
public class CvTest {
  public CvTest() {
    MinecraftForge.EVENT_BUS.addListener((RegisterCommandsEvent e) -> e.getDispatcher().register(Commands.m_82127_("cvboom")
        .then(Commands.m_82129_("who", EntityArgument.m_91449_()).executes(c -> {
          var dragon = EntityArgument.m_91452_(c, "who");
          try {
            var m = dragon.getClass().getDeclaredMethod("triggerFireBodyCrash");
            m.setAccessible(true);
            m.invoke(dragon);
          } catch (ReflectiveOperationException x) {
            throw new RuntimeException(x);
          }
          return 1;
        }))));
  }
}

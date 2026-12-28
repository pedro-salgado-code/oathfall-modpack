package diag.mixin;
import org.spongepowered.asm.mixin.*; import org.spongepowered.asm.mixin.injection.*; import org.spongepowered.asm.mixin.injection.callback.*;
@Mixin(targets="net.minecraft.world.level.levelgen.ThreadSafeLegacyRandomSource", remap=false)
public class B { @Inject(method="m_64707_", at=@At("HEAD")) private void d(int n, CallbackInfoReturnable<Integer> c) { diag.Diag.hit(this); } }

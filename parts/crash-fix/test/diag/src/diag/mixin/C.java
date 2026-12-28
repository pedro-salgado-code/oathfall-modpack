package diag.mixin;
import org.spongepowered.asm.mixin.*; import org.spongepowered.asm.mixin.injection.*; import org.spongepowered.asm.mixin.injection.callback.*;
@Mixin(value=net.minecraft.server.level.ServerLevel.class, remap=false)
public class C { @Inject(method="<init>", at=@At("RETURN")) private void d(CallbackInfo c) { diag.Diag.track(((net.minecraft.world.level.Level)(Object)this).f_46441_); } }

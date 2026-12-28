"""Edits the decompiled HealthBarRenderer.java of Neat 1.20.1-41. usage: patch.py <in> <out>"""
import sys
s = open(sys.argv[1], encoding="utf-8").read()
def sub(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a)
    s = s.replace(a, b)

# owned animals, dragons and summons are friends: no bar
sub("if (living == cameraEntity) {", "if (living == cameraEntity || living instanceof net.minecraft.world.entity.OwnableEntity owned && owned.m_21805_() != null) {")
# "only the mob you point at": looked up once per tick, seen through grass, and kept for 1.5 seconds so the bar does not flicker
sub("getEntityLookedAt(cameraEntity) != living", "!isFocused(living, cameraEntity)")
sub("Block.OUTLINE", "Block.COLLIDER")
# aim at the box that can be hit, not the drawing box: a dragon's drawing box swallows everything near it
sub("entity.m_6921_()", "entity.m_20191_().m_82400_(0.15)")
# a dragon's wing and tail boxes (listed after whole creatures) only count when no whole creature is hit
sub("if (entity.m_6087_()) {", "if (entity.m_6087_() && (foundEntity == null || !(entity instanceof net.minecraftforge.entity.PartEntity<?>))) {")
sub("   private static HitResult raycast(", '''   private static Entity focus;
   private static long lookedUp;
   private static long lastSeen;

   private static boolean isFocused(LivingEntity living, Entity camera) {
      long now = camera.m_9236_().m_46467_();
      if (now != lookedUp) {
         lookedUp = now;
         Entity seen = getEntityLookedAt(camera);
         if (seen instanceof net.minecraftforge.entity.PartEntity<?> part) {
            seen = part.getParent();
         }

         if (seen instanceof LivingEntity) {
            focus = seen;
            lastSeen = now;
         } else if (now - lastSeen > 30L || now < lastSeen) {
            focus = null;
         }
      }

      return focus == living;
   }

   private static HitResult raycast(''')
# scaled health can sit a fraction under the maximum without any hit
sub("living.m_21223_() >= living.m_21233_()) {", "living.m_21223_() >= living.m_21233_() - 0.1F) {")
# darker bar, so white numbers stand out
sub("return Mth.m_14169_(hue, 1.0F, 1.0F);", "return Mth.m_14169_(hue, 0.9F, 0.6F);")
# the whole plate is a quarter larger
assert s.count("0.0267F") > 5
s = s.replace("0.0267F", "0.0334F")
# less see-through
s = s.replace(", 0, 0, 64)", ", 0, 0, 160)").replace("(r, g, b, 127)", "(r, g, b, 235)").replace("(0, 0, 0, 127)", "(0, 0, 0, 200)").replace("m_6122_(0, 0, 0, 64)", "m_6122_(0, 0, 0, 160)")
# beyond 7 blocks the bar keeps the size it has at 7 blocks; it is drawn 3 blocks from the eye at the same
# place on screen, so the monster's own back or wings can't cover it and shader haze doesn't bleach it.
# Walking shifts the view (GameRenderer.bobView), and near things then move more on screen than far ones. bobX and bobY
# are that shift; it is taken back in part, so the bar moves exactly as much as the monster does
sub("""poseStack.m_85837_(d2, d3, d0);
            poseStack.m_85837_(0.0, (double)living.m_20206_() + NeatConfig.instance.heightAbove(), 0.0);
            poseStack.m_252781_(camera.m_253121_());""", """double away = Math.sqrt(d2 * d2 + d3 * d3 + d0 * d0);
            float far = Math.max(1.0F, (float)away / 7.0F);
            d3 += (double)living.m_20206_() + NeatConfig.instance.heightAbove() + (double)(far - 1.0F) * 0.34;
            double near = Math.min(1.0, 3.0 / Math.sqrt(d2 * d2 + d3 * d3 + d0 * d0));
            float bobX = 0.0F;
            float bobY = 0.0F;
            if ((Boolean)mc.f_91066_.m_231830_().m_231551_() && camera.m_90592_() instanceof Player walker) {
               float step = -(walker.f_19787_ + (walker.f_19787_ - walker.f_19867_) * partialTicks) * (float)Math.PI;
               float bob = Mth.m_14179_(partialTicks, walker.f_36099_, walker.f_36100_);
               bobX = Mth.m_14031_(step) * bob * 0.5F;
               bobY = -Math.abs(Mth.m_14089_(step) * bob);
            }

            poseStack.m_85837_(d2 * near, d3 * near, d0 * near);
            poseStack.m_252781_(camera.m_253121_());
            poseStack.m_252880_((1.0F - (float)near) * bobX, (float)(near - 1.0) * bobY, 0.0F);
            poseStack.m_85841_(far * (float)near, far * (float)near, far * (float)near);""")
# larger, outlined name
sub("m_92895_(name) * 0.5F;", "m_92895_(name) * 0.7F;")
sub("poseStack.m_252880_(-halfSize, -4.5F, 0.0F);\n               poseStack.m_85841_(0.5F, 0.5F, 0.5F);", "poseStack.m_252880_(-nameLen / 2.0F, -7.0F, -0.01F);\n               poseStack.m_85841_(0.7F, 0.7F, 0.7F);")
sub("mc.f_91062_.m_271703_(name, 0.0F, 0.0F, argb, false, poseStack.m_85850_().m_252922_(), buffers, DisplayMode.NORMAL, 0, 15728880);",
    "mc.f_91062_.m_168645_(net.minecraft.network.chat.Component.m_237113_(name).m_7532_(), 0.0F, 0.0F, argb, 0xFF000000, poseStack.m_85850_().m_252922_(), buffers, 15728880);")
# one large outlined "28 / 37" in the middle of the bar replaces the three small numbers
sub("float halfSize = Math.max((float)NeatConfig.instance.plateSize(), nameLen / 2.0F + 10.0F);",
    '''DecimalFormat health_format = new DecimalFormat(NeatConfig.instance.decimalFormat());
            String hpStr = health_format.format(Math.ceil(living.m_21223_())) + " / " + health_format.format(Math.ceil(living.m_21233_() - 0.01F));
            float hpScale = 0.8F;
            float hpLen = (float)mc.f_91062_.m_92895_(hpStr) * hpScale;
            float halfSize = Math.max(Math.max((float)NeatConfig.instance.plateSize(), nameLen / 2.0F + 3.0F), hpLen / 2.0F + 3.0F);''')
a = s.index("float healthValueTextScale"); b = s.index("if (NeatConfig.instance.enableDebugInfo()")
b2 = s.index("poseStack.m_85849_();", b)
s = s[:a] + '''poseStack.m_85836_();
            poseStack.m_252880_(-hpLen / 2.0F, ((float)barHeight - 7.0F * hpScale) / 2.0F, -0.01F);
            poseStack.m_85841_(hpScale, hpScale, hpScale);
            mc.f_91062_.m_168645_(net.minecraft.network.chat.Component.m_237113_(hpStr).m_7532_(), 0.0F, 0.0F, argb, 0xFF000000, poseStack.m_85850_().m_252922_(), buffers, 15728880);
            ''' + s[b2:]
open(sys.argv[2], "w", encoding="utf-8").write(s)

package oathfall.gibs;

import com.github.L_Ender.lionfishapi.client.model.tools.AdvancedEntityModel;
import com.github.L_Ender.lionfishapi.client.model.tools.AdvancedModelBox;
import com.github.L_Ender.lionfishapi.client.model.tools.LionfishModelRenderUtils.ModelBox;
import com.github.L_Ender.lionfishapi.client.model.tools.BasicModelPart;
import fonnymunkey.gibbed.client.gib.AbstractGib;
import fonnymunkey.gibbed.client.gib.handler.IGibModelHandler;
import it.unimi.dsi.fastutil.objects.ObjectListIterator;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashSet;
import java.util.LinkedList;
import java.util.List;
import java.util.Map;
import java.util.Queue;
import java.util.Set;
import java.util.Map.Entry;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.world.entity.LivingEntity;
import org.joml.Matrix4f;

public class LionfishGibModelHandler implements IGibModelHandler {
   @Override
   public boolean canHandle(EntityRenderer<?> renderer) {
      if (renderer instanceof LivingEntityRenderer<?, ?> livingRenderer && livingRenderer.m_7200_() instanceof AdvancedEntityModel) {
         return true;
      }

      return false;
   }

   @Override
   public Object getGibCacheKey(LivingEntity entity, EntityRenderer<?> renderer) {
      return renderer instanceof LivingEntityRenderer<?, ?> livingRenderer ? livingRenderer.m_7200_() : null;
   }

   @Override
   public List<AbstractGib> generateGibs(Object cacheKey, LivingEntity entity, EntityRenderer<?> renderer, float maxBranchSizeRatio, float maxBranchesRatio) {
      if (!(cacheKey instanceof AdvancedEntityModel<?> model)) {
         return Collections.emptyList();
      } else {
         LinkedHashSet<AdvancedModelBox> modelBoxes = new LinkedHashSet<>();

         for (BasicModelPart part : List.of(model.root())) {
            if (part instanceof AdvancedModelBox box) {
               modelBoxes.add(box);
            }
         }

         if (modelBoxes.isEmpty()) {
            return Collections.emptyList();
         } else {
            Set<AdvancedModelBox> nestedBoxes = new HashSet<>();

            for (AdvancedModelBox box : modelBoxes) {
               collectChildren(box, nestedBoxes);
            }

            List<AdvancedModelBox> rootBoxes = new ArrayList<>();

            for (AdvancedModelBox box : modelBoxes) {
               if (!nestedBoxes.contains(box)) {
                  rootBoxes.add(box);
               }
            }

            return !(maxBranchSizeRatio <= 0.0F) && !(maxBranchesRatio <= 0.0F) && !nestedBoxes.isEmpty()
               ? generateGibsBranched(rootBoxes, maxBranchSizeRatio, maxBranchesRatio)
               : generateGibsSimple(rootBoxes);
         }
      }
   }

   private static List<AdvancedModelBox> getChildren(AdvancedModelBox box) {
      List<AdvancedModelBox> children = new ArrayList<>();
      ObjectListIterator var2 = box.childModels.iterator();

      while (var2.hasNext()) {
         BasicModelPart child = (BasicModelPart)var2.next();
         if (child instanceof AdvancedModelBox childBox) {
            children.add(childBox);
         }
      }

      return children;
   }

   private static void collectChildren(AdvancedModelBox box, Set<AdvancedModelBox> children) {
      for (AdvancedModelBox child : getChildren(box)) {
         if (children.add(child)) {
            collectChildren(child, children);
         }
      }
   }

   private static Map<AdvancedModelBox, Matrix4f> computeParentTransforms(List<AdvancedModelBox> rootBoxes) {
      Map<AdvancedModelBox, Matrix4f> transforms = new HashMap<>();

      for (AdvancedModelBox root : rootBoxes) {
         diveTransforms(root, new Matrix4f(), transforms);
      }

      return transforms;
   }

   private static void diveTransforms(AdvancedModelBox box, Matrix4f parentTransform, Map<AdvancedModelBox, Matrix4f> transforms) {
      transforms.put(box, parentTransform);
      Matrix4f childTransform = new Matrix4f(parentTransform);
      LionfishGib.applyRestTransform(childTransform, box);

      for (AdvancedModelBox child : getChildren(box)) {
         diveTransforms(child, childTransform, transforms);
      }
   }

   private static List<AbstractGib> generateGibsSimple(List<AdvancedModelBox> rootBoxes) {
      Map<AdvancedModelBox, Matrix4f> parentTransforms = computeParentTransforms(rootBoxes);
      List<AbstractGib> generatedGibs = new ArrayList<>();

      for (Entry<AdvancedModelBox, Matrix4f> entry : parentTransforms.entrySet()) {
         AbstractGib gib = new LionfishGib(entry.getKey(), false, entry.getValue());
         if (gib.valid()) {
            generatedGibs.add(gib);
         }
      }

      return generatedGibs;
   }

   private static List<AbstractGib> generateGibsBranched(List<AdvancedModelBox> rootBoxes, float maxBranchSizeRatio, float maxBranchesRatio) {
      Map<AdvancedModelBox, Matrix4f> parentTransforms = computeParentTransforms(rootBoxes);
      LionfishGibModelHandler.FullBody fullBody = new LionfishGibModelHandler.FullBody(rootBoxes);
      if (!fullBody.valid()) {
         return Collections.emptyList();
      } else {
         float fullArea = fullBody.dX() * fullBody.dY() * fullBody.dZ();
         float maxBranchSize = maxBranchSizeRatio * fullArea;
         float maxBranchFill = maxBranchesRatio * fullArea;
         List<AbstractGib> generatedGibs = new ArrayList<>();
         float branchFill = 0.0F;
         Queue<AdvancedModelBox> rootQueue = new LinkedList<>(rootBoxes);

         while (!rootQueue.isEmpty()) {
            AdvancedModelBox box = rootQueue.poll();
            List<AdvancedModelBox> children = getChildren(box);
            if (!children.isEmpty() && branchFill < maxBranchFill) {
               AbstractGib gibBranch = new LionfishGib(box, true, parentTransforms.get(box));
               if (gibBranch.valid()) {
                  float branchSize = gibBranch.dX(1.0F) * gibBranch.dY(1.0F) * gibBranch.dZ(1.0F);
                  if (branchSize <= maxBranchSize && branchFill + branchSize <= maxBranchFill) {
                     generatedGibs.add(gibBranch);
                     branchFill += branchSize;
                     continue;
                  }
               }
            }

            AbstractGib gibSingle = new LionfishGib(box, false, parentTransforms.get(box));
            if (gibSingle.valid()) {
               generatedGibs.add(gibSingle);
            }

            rootQueue.addAll(children);
         }

         return generatedGibs;
      }
   }

   protected static class FullBody {
      private float minX = Float.MAX_VALUE;
      private float minY = Float.MAX_VALUE;
      private float minZ = Float.MAX_VALUE;
      private float maxX = -Float.MAX_VALUE;
      private float maxY = -Float.MAX_VALUE;
      private float maxZ = -Float.MAX_VALUE;

      protected FullBody(List<AdvancedModelBox> boxes) {
         for (AdvancedModelBox box : boxes) {
            this.diveCubes(box, box.defaultPositionX, box.defaultPositionY, box.defaultPositionZ);
         }
      }

      protected float dX() {
         return this.maxX - this.minX;
      }

      protected float dY() {
         return this.maxY - this.minY;
      }

      protected float dZ() {
         return this.maxZ - this.minZ;
      }

      protected boolean valid() {
         return this.minX != Float.MAX_VALUE
            && this.minY != Float.MAX_VALUE
            && this.minZ != Float.MAX_VALUE
            && this.maxX != -Float.MAX_VALUE
            && this.maxY != -Float.MAX_VALUE
            && this.maxZ != -Float.MAX_VALUE;
      }

      protected void diveCubes(AdvancedModelBox box, float rotPointX, float rotPointY, float rotPointZ) {
         ObjectListIterator var5 = box.cubeList.iterator();

         while (var5.hasNext()) {
            ModelBox cube = (ModelBox)var5.next();
            if (cube.posX1 + rotPointX < this.minX) {
               this.minX = cube.posX1 + rotPointX;
            }

            if (cube.posX2 + rotPointX > this.maxX) {
               this.maxX = cube.posX2 + rotPointX;
            }

            if (cube.posY1 + rotPointY < this.minY) {
               this.minY = cube.posY1 + rotPointY;
            }

            if (cube.posY2 + rotPointY > this.maxY) {
               this.maxY = cube.posY2 + rotPointY;
            }

            if (cube.posZ1 + rotPointZ < this.minZ) {
               this.minZ = cube.posZ1 + rotPointZ;
            }

            if (cube.posZ2 + rotPointZ > this.maxZ) {
               this.maxZ = cube.posZ2 + rotPointZ;
            }
         }

         for (AdvancedModelBox child : LionfishGibModelHandler.getChildren(box)) {
            this.diveCubes(child, rotPointX + child.defaultPositionX, rotPointY + child.defaultPositionY, rotPointZ + child.defaultPositionZ);
         }
      }
   }
}

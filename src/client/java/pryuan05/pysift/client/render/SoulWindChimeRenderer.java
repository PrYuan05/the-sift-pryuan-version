package pryuan05.pysift.client.render;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.block.BlockModelRenderState;
import net.minecraft.client.renderer.block.BlockModelResolver;
import net.minecraft.client.renderer.block.model.BlockDisplayContext;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderer;
import net.minecraft.client.renderer.blockentity.BlockEntityRendererProvider;
import net.minecraft.client.renderer.blockentity.state.BlockEntityRenderState;
import net.minecraft.client.renderer.feature.ModelFeatureRenderer;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import pryuan05.pysift.block.SiftDecorBlocks;
import pryuan05.pysift.block.entity.SoulWindChimeBlockEntity;

/**
 * 靈魂風鈴渲染器：以天花板懸掛點 (0.5, 1.0, 0.5) 為支點，平時隨微風輕輕搖曳，
 * 被吹起、點擊或走過時呈現類似原版鈴鐺的阻尼鐘擺搖晃與微微旋轉！
 */
public class SoulWindChimeRenderer implements BlockEntityRenderer<SoulWindChimeBlockEntity, SoulWindChimeRenderer.ChimeRenderState> {
    private final BlockModelResolver blockModels;

    public SoulWindChimeRenderer(BlockEntityRendererProvider.Context context) {
        this.blockModels = context.blockModelResolver();
    }

    @Override
    public ChimeRenderState createRenderState() {
        return new ChimeRenderState();
    }

    @Override
    public void extractRenderState(SoulWindChimeBlockEntity chime, ChimeRenderState state, float partialTick, Vec3 cameraPos,
                                   ModelFeatureRenderer.CrumblingOverlay breakProgress) {
        BlockEntityRenderer.super.extractRenderState(chime, state, partialTick, cameraPos, breakProgress);
        Level level = chime.getLevel();
        float now = level == null ? 0.0f : level.getGameTime() + partialTick;
        BlockPos pos = chime.getBlockPos();
        float phase = pos.getX() * 0.73f + pos.getZ() * 1.17f + pos.getY() * 0.41f;

        // 1. 柔和微風常態搖曳（±2.5°）
        float swayX = (float) Math.sin(now * 0.065f + phase) * 2.5f;
        float swayZ = (float) Math.cos(now * 0.052f + phase * 1.3f) * 2.2f;
        float twistY = (float) Math.sin(now * 0.04f + phase) * 3.0f;

        // 2. 被吹起／點擊／走過時的原版鈴鐺式阻尼鐘擺搖晃（最大 ±24°，55 tick 內自然衰減）
        float elapsed = now - chime.getSwayStartTick();
        if (elapsed >= 0.0f && elapsed < SoulWindChimeBlockEntity.SWAY_DURATION_TICKS && chime.getSwayStrength() > 0.01f) {
            float decay = (float) Math.exp(-elapsed * 0.055);
            float bellSwing = (float) Math.sin(elapsed * 0.46) * decay * 24.0f * chime.getSwayStrength();
            Direction dir = chime.getSwayDir();
            // 支點在頂端 (0, 1, 0)，向下垂的風鈴繞 +X 正旋轉會往 -Z (NORTH) 擺、繞 +Z 正旋轉會往 +X (EAST) 擺
            if (dir == Direction.NORTH || dir == Direction.SOUTH) {
                swayX += (dir == Direction.NORTH ? bellSwing : -bellSwing);
                swayZ += bellSwing * 0.18f;
            } else {
                swayZ += (dir == Direction.EAST ? bellSwing : -bellSwing);
                swayX += bellSwing * 0.18f;
            }
            twistY += (float) Math.cos(elapsed * 0.35) * decay * 10.0f * chime.getSwayStrength();
        }

        state.swayX = swayX;
        state.swayZ = swayZ;
        state.twistY = twistY;
        blockModels.update(state.block, SiftDecorBlocks.SOUL_WIND_CHIME.defaultBlockState(), BlockDisplayContext.create());
    }

    @Override
    public void submit(ChimeRenderState s, PoseStack poseStack, SubmitNodeCollector collector, CameraRenderState camera) {
        poseStack.pushPose();
        // 支點鎖定在天花板懸掛點 (0.5, 1.0, 0.5)
        poseStack.translate(0.5f, 1.0f, 0.5f);
        poseStack.rotateDegrees(Axis.XP, s.swayX);
        poseStack.rotateDegrees(Axis.ZP, s.swayZ);
        poseStack.rotateDegrees(Axis.YP, s.twistY);
        poseStack.translate(-0.5f, -1.0f, -0.5f);
        s.block.submit(poseStack, collector, s.lightCoords, OverlayTexture.NO_OVERLAY, 0);
        poseStack.popPose();
    }

    public static class ChimeRenderState extends BlockEntityRenderState {
        public final BlockModelRenderState block = new BlockModelRenderState();
        public float swayX;
        public float swayZ;
        public float twistY;
    }
}

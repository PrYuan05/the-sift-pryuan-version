package pryuan05.pysift.block.entity;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import pryuan05.pysift.block.SiftDecorBlocks;

/**
 * 靈魂風鈴方塊實體：記錄風鈴被點擊、玩家走過或微風吹過時的擺動起始時間、方向與強度，
 * 由客戶端 {@code SoulWindChimeRenderer} 繪製類似原版鈴鐺的阻尼鐘擺搖晃動畫。
 */
public class SoulWindChimeBlockEntity extends BlockEntity {
    public static final int SWAY_DURATION_TICKS = 55;
    private long swayStartTick = -1000L;
    private float swayStrength = 0.0f;
    private Direction swayDir = Direction.NORTH;

    public SoulWindChimeBlockEntity(BlockPos pos, BlockState state) {
        super(SiftDecorBlocks.SOUL_WIND_CHIME_ENTITY, pos, state);
    }

    @Override
    public boolean triggerEvent(int id, int param) {
        if (id == 1 && this.level != null) {
            this.swayStartTick = this.level.getGameTime();
            this.swayStrength = 1.0f;
            Direction dir = Direction.from3DDataValue(param);
            this.swayDir = dir.getAxis().isHorizontal() ? dir : Direction.NORTH;
            return true;
        }
        return super.triggerEvent(id, param);
    }

    /** 客戶端微風吹過時觸發較輕柔的擺動（若目前正在劇烈搖晃中則不覆蓋）。 */
    public void triggerWindGust(RandomSource random) {
        if (this.level == null) {
            return;
        }
        long elapsed = this.level.getGameTime() - this.swayStartTick;
        if (elapsed >= 0 && elapsed < 25 && this.swayStrength > 0.6f) {
            return;
        }
        this.swayStartTick = this.level.getGameTime();
        this.swayStrength = 0.55f;
        this.swayDir = Direction.Plane.HORIZONTAL.getRandomDirection(random);
    }

    public long getSwayStartTick() {
        return swayStartTick;
    }

    public float getSwayStrength() {
        return swayStrength;
    }

    public Direction getSwayDir() {
        return swayDir;
    }
}

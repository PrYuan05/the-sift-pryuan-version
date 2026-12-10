package pryuan05.pysift.block;

import net.fabricmc.fabric.api.object.builder.v1.block.entity.FabricBlockEntityTypeBuilder;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.Registry;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.ItemTags;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.InsideBlockEffectApplier;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.DyeColor;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.ScheduledTickAccess;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.EntityBlock;
import net.minecraft.world.level.block.LanternBlock;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.SupportType;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;
import pryuan05.pysift.PySift;
import pryuan05.pysift.block.entity.SoulWindChimeBlockEntity;
import pryuan05.pysift.item.ModItems;
import pryuan05.pysift.item.SiftCreativeTabs;
import pryuan05.pysift.sound.ModSounds;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Function;

/**
 * 隙浮新裝飾方塊：
 * <ul>
 *   <li>{@link #SOUL_WIND_CHIME}：靈魂風鈴（懸掛式，右鍵／經過／微風吹過會發出清脆五聲音階鈴聲與音符）</li>
 *   <li>{@link #ECHO_BRAZIER}：迴音火盆（原版動態靈魂火，可點燃／熄滅，15 級照明）</li>
 *   <li>{@link #BLUB_JELLY_LAMP}：噗魯怪果凍燈（半透明水藍果凍方塊＋垂耳＋內部懸浮大眼，右鍵會發出可愛噗啾聲與泡泡）</li>
 *   <li>{@link #SIFT_LANTERNS}：9 色隙浮紙燈籠（沿用 {@link SiftColors} 9 種隙浮色，支援擺放與懸掛）</li>
 * </ul>
 */
public final class SiftDecorBlocks {
    public static Block SOUL_WIND_CHIME;
    public static BlockEntityType<SoulWindChimeBlockEntity> SOUL_WIND_CHIME_ENTITY;
    public static Block ECHO_BRAZIER;
    public static Block BLUB_JELLY_LAMP;
    public static final Map<SiftColors.SiftColor, Block> SIFT_LANTERNS = new LinkedHashMap<>();
    public static final Map<DyeColor, Block> VANILLA_LANTERNS = new LinkedHashMap<>();
    private static final List<Item> ITEMS = new ArrayList<>();

    private SiftDecorBlocks() {
    }

    public static void register() {
        SOUL_WIND_CHIME = registerBlock("soul_wind_chime", SoulWindChimeBlock::new,
                BlockBehaviour.Properties.of()
                        .mapColor(MapColor.DIAMOND)
                        .strength(1.2f, 2.0f)
                        .sound(SoundType.AMETHYST)
                        .lightLevel(s -> 7)
                        .noOcclusion());

        SOUL_WIND_CHIME_ENTITY = Registry.register(
                BuiltInRegistries.BLOCK_ENTITY_TYPE,
                PySift.id("soul_wind_chime"),
                FabricBlockEntityTypeBuilder.create(SoulWindChimeBlockEntity::new, SOUL_WIND_CHIME).build());

        ECHO_BRAZIER = registerBlock("echo_brazier", EchoBrazierBlock::new,
                BlockBehaviour.Properties.of()
                        .mapColor(MapColor.DEEPSLATE)
                        .strength(2.5f, 6.0f)
                        .requiresCorrectToolForDrops()
                        .sound(SoundType.DEEPSLATE)
                        .lightLevel(s -> s.getValue(EchoBrazierBlock.LIT) ? 15 : 0)
                        .noOcclusion());

        BLUB_JELLY_LAMP = registerBlock("blub_jelly_lamp", BlubJellyLampBlock::new,
                BlockBehaviour.Properties.of()
                        .mapColor(MapColor.COLOR_LIGHT_BLUE)
                        .strength(0.4f, 1.0f)
                        .sound(SoundType.SLIME_BLOCK)
                        .lightLevel(s -> 12)
                        .noOcclusion());

        // 9 色隙浮專屬紙燈籠
        for (SiftColors.SiftColor color : SiftColors.SiftColor.values()) {
            Block lantern = registerBlock(color.id + "_sift_lantern", LanternBlock::new,
                    BlockBehaviour.Properties.of()
                            .mapColor(MapColor.WOOD)
                            .strength(1.8f, 3.0f)
                            .sound(SoundType.LANTERN)
                            .lightLevel(s -> 15)
                            .noOcclusion());
            SIFT_LANTERNS.put(color, lantern);
            SiftColors.TINTS.put(lantern, color.rgb);
        }

        // 16 色原版染料紙燈籠（總計完整支援 25 色！）
        for (DyeColor color : DyeColor.values()) {
            Block lantern = registerBlock(color.getName() + "_sift_lantern", LanternBlock::new,
                    BlockBehaviour.Properties.of()
                            .mapColor(color.getMapColor())
                            .strength(1.8f, 3.0f)
                            .sound(SoundType.LANTERN)
                            .lightLevel(s -> 15)
                            .noOcclusion());
            VANILLA_LANTERNS.put(color, lantern);
            SiftColors.TINTS.put(lantern, color.getTextureDiffuseColor() & 0x00FFFFFF);
        }

        SiftCreativeTabs.source(ModItems.BLOCKS_TAB_KEY, output -> ITEMS.forEach(output::accept));
    }

    private static Block registerBlock(String name, Function<BlockBehaviour.Properties, Block> factory, BlockBehaviour.Properties props) {
        ResourceKey<Block> bk = ResourceKey.create(Registries.BLOCK, PySift.id(name));
        Block block = Registry.register(BuiltInRegistries.BLOCK, bk, factory.apply(props.setId(bk)));
        ResourceKey<Item> ik = ResourceKey.create(Registries.ITEM, PySift.id(name));
        Item item = Registry.register(BuiltInRegistries.ITEM, ik, new BlockItem(block, new Item.Properties().setId(ik)));
        ITEMS.add(item);
        return block;
    }

    // ------------------------------------------------------------------ 1. Soul Wind Chime (animated like a Bell!)
    public static class SoulWindChimeBlock extends Block implements EntityBlock {
        private static final VoxelShape SHAPE = Block.box(4, 1, 4, 12, 16, 12);
        private static final float[] PENTATONIC = {1.0f, 1.122f, 1.26f, 1.498f, 1.682f, 2.0f};

        public SoulWindChimeBlock(Properties props) {
            super(props);
        }

        @Override
        public BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
            return new SoulWindChimeBlockEntity(pos, state);
        }

        @Override
        protected RenderShape getRenderShape(BlockState state) {
            // 由 SoulWindChimeRenderer 以天花板支點繪製鐘擺搖晃動畫，避免靜態重複渲染
            return RenderShape.INVISIBLE;
        }

        @Override
        protected boolean triggerEvent(BlockState state, Level level, BlockPos pos, int id, int param) {
            super.triggerEvent(state, level, pos, id, param);
            BlockEntity be = level.getBlockEntity(pos);
            return be != null && be.triggerEvent(id, param);
        }

        @Override
        protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
            return SHAPE;
        }

        @Override
        protected boolean canSurvive(BlockState state, LevelReader level, BlockPos pos) {
            BlockPos above = pos.above();
            return Block.canSupportCenter(level, above, Direction.DOWN) || level.getBlockState(above).isFaceSturdy(level, above, Direction.DOWN, SupportType.CENTER);
        }

        @Override
        protected BlockState updateShape(BlockState state, LevelReader level, ScheduledTickAccess tickAccess, BlockPos pos,
                                         Direction dir, BlockPos neighborPos, BlockState neighborState, RandomSource random) {
            if (dir == Direction.UP && !canSurvive(state, level, pos)) {
                return Blocks.AIR.defaultBlockState();
            }
            return super.updateShape(state, level, tickAccess, pos, dir, neighborPos, neighborState, random);
        }

        @Override
        protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
            chime(level, pos, 0.9f, player.getDirection());
            return InteractionResult.SUCCESS;
        }

        @Override
        protected void entityInside(BlockState state, Level level, BlockPos pos, Entity entity, InsideBlockEffectApplier applier, boolean inside) {
            if (!level.isClientSide() && level.getGameTime() % 18 == 0 && entity.getDeltaMovement().horizontalDistanceSqr() > 0.002) {
                chime(level, pos, 0.55f, entity.getDirection());
            }
        }

        private void chime(Level level, BlockPos pos, float volume, Direction dir) {
            float pitch = PENTATONIC[level.getRandom().nextInt(PENTATONIC.length)];
            if (!level.isClientSide()) {
                level.blockEvent(pos, this, 1, dir.get3DDataValue());
                level.playSound(null, pos, SoundEvents.AMETHYST_BLOCK_CHIME, SoundSource.BLOCKS, volume, pitch);
                level.playSound(null, pos, SoundEvents.NOTE_BLOCK_CHIME.value(), SoundSource.BLOCKS, volume * 0.65f, pitch);
            } else {
                level.addParticle(ParticleTypes.NOTE, pos.getX() + 0.5, pos.getY() + 0.35, pos.getZ() + 0.5,
                        level.getRandom().nextDouble(), 0.0, 0.0);
                level.addParticle(ParticleTypes.SCULK_SOUL, pos.getX() + 0.5, pos.getY() + 0.25, pos.getZ() + 0.5,
                        0.0, 0.02, 0.0);
            }
        }

        @Override
        public void animateTick(BlockState state, Level level, BlockPos pos, RandomSource random) {
            if (random.nextInt(14) == 0) {
                if (level.getBlockEntity(pos) instanceof SoulWindChimeBlockEntity be) {
                    be.triggerWindGust(random);
                }
                float pitch = PENTATONIC[random.nextInt(PENTATONIC.length)];
                level.playLocalSound(pos.getX() + 0.5, pos.getY() + 0.5, pos.getZ() + 0.5,
                        SoundEvents.AMETHYST_BLOCK_CHIME, SoundSource.AMBIENT, 0.35f, pitch, false);
                level.addParticle(ParticleTypes.NOTE, pos.getX() + 0.5 + (random.nextDouble() - 0.5) * 0.3,
                        pos.getY() + 0.3, pos.getZ() + 0.5 + (random.nextDouble() - 0.5) * 0.3,
                        random.nextDouble(), 0.0, 0.0);
            }
        }
    }

    // ------------------------------------------------------------------ 2. Echo Brazier
    public static class EchoBrazierBlock extends Block {
        public static final BooleanProperty LIT = BlockStateProperties.LIT;
        private static final VoxelShape SHAPE = Block.box(1, 0, 1, 15, 9, 15);

        public EchoBrazierBlock(Properties props) {
            super(props);
            this.registerDefaultState(this.stateDefinition.any().setValue(LIT, true));
        }

        @Override
        protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
            builder.add(LIT);
        }

        @Override
        protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
            return SHAPE;
        }

        @Override
        protected InteractionResult useItemOn(ItemStack stack, BlockState state, Level level, BlockPos pos,
                                              Player player, InteractionHand hand, BlockHitResult hit) {
            boolean lit = state.getValue(LIT);
            if (!lit && (stack.is(Items.FLINT_AND_STEEL) || stack.is(Items.FIRE_CHARGE))) {
                if (!level.isClientSide()) {
                    level.setBlock(pos, state.setValue(LIT, true), Block.UPDATE_ALL);
                    level.playSound(null, pos, SoundEvents.FLINTANDSTEEL_USE, SoundSource.BLOCKS, 1.0f, 1.0f);
                }
                return InteractionResult.SUCCESS;
            }
            if (lit && stack.is(ItemTags.SHOVELS)) {
                if (!level.isClientSide()) {
                    level.setBlock(pos, state.setValue(LIT, false), Block.UPDATE_ALL);
                    level.playSound(null, pos, SoundEvents.FIRE_EXTINGUISH, SoundSource.BLOCKS, 0.8f, 1.0f);
                }
                return InteractionResult.SUCCESS;
            }
            return InteractionResult.TRY_WITH_EMPTY_HAND;
        }

        @Override
        protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
            if (state.getValue(LIT) && player.isShiftKeyDown()) {
                if (!level.isClientSide()) {
                    level.setBlock(pos, state.setValue(LIT, false), Block.UPDATE_ALL);
                    level.playSound(null, pos, SoundEvents.FIRE_EXTINGUISH, SoundSource.BLOCKS, 0.7f, 1.1f);
                }
                return InteractionResult.SUCCESS;
            }
            return InteractionResult.PASS;
        }

        @Override
        public void animateTick(BlockState state, Level level, BlockPos pos, RandomSource random) {
            if (!state.getValue(LIT)) {
                return;
            }
            if (random.nextInt(10) == 0) {
                level.playLocalSound(pos.getX() + 0.5, pos.getY() + 0.5, pos.getZ() + 0.5,
                        SoundEvents.CAMPFIRE_CRACKLE, SoundSource.BLOCKS, 0.35f + random.nextFloat() * 0.25f,
                        0.85f + random.nextFloat() * 0.3f, false);
            }
            if (random.nextInt(3) == 0) {
                level.addParticle(ParticleTypes.SCULK_SOUL,
                        pos.getX() + 0.5 + (random.nextDouble() - 0.5) * 0.35,
                        pos.getY() + 0.65,
                        pos.getZ() + 0.5 + (random.nextDouble() - 0.5) * 0.35,
                        0.0, 0.03 + random.nextDouble() * 0.02, 0.0);
            }
            if (random.nextInt(5) == 0) {
                level.addParticle(ParticleTypes.SMOKE,
                        pos.getX() + 0.5 + (random.nextDouble() - 0.5) * 0.3,
                        pos.getY() + 0.85,
                        pos.getZ() + 0.5 + (random.nextDouble() - 0.5) * 0.3,
                        0.0, 0.03, 0.0);
            }
        }
    }

    // ------------------------------------------------------------------ 3. Blub Jelly Lamp
    public static class BlubJellyLampBlock extends Block {
        public static final EnumProperty<Direction> FACING = BlockStateProperties.HORIZONTAL_FACING;
        private static final VoxelShape SHAPE = Block.box(4, 0, 4, 12, 10, 12);

        public BlubJellyLampBlock(Properties props) {
            super(props);
            this.registerDefaultState(this.stateDefinition.any().setValue(FACING, Direction.NORTH));
        }

        @Override
        protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
            builder.add(FACING);
        }

        @Override
        public BlockState getStateForPlacement(BlockPlaceContext ctx) {
            // Model front (eyes) faces NORTH by default -> turn toward player
            return this.defaultBlockState().setValue(FACING, ctx.getHorizontalDirection().getOpposite());
        }

        @Override
        protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
            return SHAPE;
        }

        @Override
        protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
            if (!level.isClientSide()) {
                level.playSound(null, pos, ModSounds.BLUB_JUMP,
                        SoundSource.BLOCKS, 0.7f, 1.35f + level.getRandom().nextFloat() * 0.25f);
            } else {
                for (int i = 0; i < 4; i++) {
                    level.addParticle(ParticleTypes.BUBBLE_POP,
                            pos.getX() + 0.5 + (level.getRandom().nextDouble() - 0.5) * 0.45,
                            pos.getY() + 0.6 + level.getRandom().nextDouble() * 0.25,
                            pos.getZ() + 0.5 + (level.getRandom().nextDouble() - 0.5) * 0.45,
                            0.0, 0.04, 0.0);
                }
            }
            return InteractionResult.SUCCESS;
        }

        @Override
        public void animateTick(BlockState state, Level level, BlockPos pos, RandomSource random) {
            if (random.nextInt(16) == 0) {
                level.addParticle(ParticleTypes.GLOW,
                        pos.getX() + 0.5 + (random.nextDouble() - 0.5) * 0.45,
                        pos.getY() + 0.55 + random.nextDouble() * 0.3,
                        pos.getZ() + 0.5 + (random.nextDouble() - 0.5) * 0.45,
                        0.0, 0.015, 0.0);
            }
        }
    }
}

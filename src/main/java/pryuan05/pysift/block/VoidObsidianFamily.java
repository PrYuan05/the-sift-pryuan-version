package pryuan05.pysift.block;

import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.SlabBlock;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.WallBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import pryuan05.pysift.PySift;
import pryuan05.pysift.item.ModItems;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Function;

/**
 * 虛空黑曜石（靈魂晶洞的外殼）的其他建材，與 {@link VoidStoneFamily} 同一套形式：
 * 磨製、磚瓦、裂紋石磚、裂紋磚瓦、平滑（各含半磚／階梯／牆）與柱。
 * 虛空黑曜石本體、石磚、浮雕石磚與它們的半磚／階梯／牆在 {@link ModBlocks} 的建材組。
 * <ul>
 *   <li>方塊性質複製原版石頭系的對應方塊（虛空黑曜石在 ModBlocks 是 Mat.STONE）。</li>
 *   <li>資源由 {@code python -I tools/worldgen/build_void_stone_family.py . --stone void_obsidian} 從原版深板岩／平滑石／
 *       石英柱複製改寫產生，貼圖由 tools/worldgen/paint_void_obsidian.py 繪製。</li>
 * </ul>
 */
public final class VoidObsidianFamily {
    private static final List<Item> ITEMS = new ArrayList<>();

    public static final Block POLISHED_VOID_OBSIDIAN = block("polished_void_obsidian", Block::new, Blocks.POLISHED_ANDESITE);
    public static final Block POLISHED_VOID_OBSIDIAN_SLAB = block("polished_void_obsidian_slab", SlabBlock::new, Blocks.POLISHED_ANDESITE_SLAB);
    public static final Block POLISHED_VOID_OBSIDIAN_STAIRS = block("polished_void_obsidian_stairs",
            p -> new StairBlock(POLISHED_VOID_OBSIDIAN.defaultBlockState(), p), Blocks.POLISHED_ANDESITE_STAIRS);
    public static final Block POLISHED_VOID_OBSIDIAN_WALL = block("polished_void_obsidian_wall", WallBlock::new, Blocks.ANDESITE_WALL);

    public static final Block VOID_OBSIDIAN_TILES = block("void_obsidian_tiles", Block::new, Blocks.STONE_BRICKS);
    public static final Block VOID_OBSIDIAN_TILE_SLAB = block("void_obsidian_tile_slab", SlabBlock::new, Blocks.STONE_BRICK_SLAB);
    public static final Block VOID_OBSIDIAN_TILE_STAIRS = block("void_obsidian_tile_stairs",
            p -> new StairBlock(VOID_OBSIDIAN_TILES.defaultBlockState(), p), Blocks.STONE_BRICK_STAIRS);
    public static final Block VOID_OBSIDIAN_TILE_WALL = block("void_obsidian_tile_wall", WallBlock::new, Blocks.STONE_BRICK_WALL);

    public static final Block CRACKED_VOID_OBSIDIAN_BRICKS = block("cracked_void_obsidian_bricks", Block::new, Blocks.CRACKED_STONE_BRICKS);
    public static final Block CRACKED_VOID_OBSIDIAN_BRICK_SLAB = block("cracked_void_obsidian_brick_slab", SlabBlock::new, Blocks.STONE_BRICK_SLAB);
    public static final Block CRACKED_VOID_OBSIDIAN_BRICK_STAIRS = block("cracked_void_obsidian_brick_stairs",
            p -> new StairBlock(CRACKED_VOID_OBSIDIAN_BRICKS.defaultBlockState(), p), Blocks.STONE_BRICK_STAIRS);
    public static final Block CRACKED_VOID_OBSIDIAN_BRICK_WALL = block("cracked_void_obsidian_brick_wall", WallBlock::new, Blocks.STONE_BRICK_WALL);

    public static final Block CRACKED_VOID_OBSIDIAN_TILES = block("cracked_void_obsidian_tiles", Block::new, Blocks.CRACKED_STONE_BRICKS);
    public static final Block CRACKED_VOID_OBSIDIAN_TILE_SLAB = block("cracked_void_obsidian_tile_slab", SlabBlock::new, Blocks.STONE_BRICK_SLAB);
    public static final Block CRACKED_VOID_OBSIDIAN_TILE_STAIRS = block("cracked_void_obsidian_tile_stairs",
            p -> new StairBlock(CRACKED_VOID_OBSIDIAN_TILES.defaultBlockState(), p), Blocks.STONE_BRICK_STAIRS);
    public static final Block CRACKED_VOID_OBSIDIAN_TILE_WALL = block("cracked_void_obsidian_tile_wall", WallBlock::new, Blocks.STONE_BRICK_WALL);

    public static final Block SMOOTH_VOID_OBSIDIAN = block("smooth_void_obsidian", Block::new, Blocks.SMOOTH_STONE);
    public static final Block SMOOTH_VOID_OBSIDIAN_SLAB = block("smooth_void_obsidian_slab", SlabBlock::new, Blocks.SMOOTH_STONE_SLAB);
    public static final Block SMOOTH_VOID_OBSIDIAN_STAIRS = block("smooth_void_obsidian_stairs",
            p -> new StairBlock(SMOOTH_VOID_OBSIDIAN.defaultBlockState(), p), Blocks.STONE_STAIRS);
    public static final Block SMOOTH_VOID_OBSIDIAN_WALL = block("smooth_void_obsidian_wall", WallBlock::new, Blocks.STONE_BRICK_WALL);

    public static final Block VOID_OBSIDIAN_PILLAR = block("void_obsidian_pillar", RotatedPillarBlock::new, Blocks.STONE);

    private VoidObsidianFamily() {
    }

    private static Block block(String name, Function<BlockBehaviour.Properties, Block> factory, Block copyFrom) {
        ResourceKey<Block> blockKey = ResourceKey.create(Registries.BLOCK, PySift.id(name));
        ResourceKey<Item> itemKey = ResourceKey.create(Registries.ITEM, PySift.id(name));
        Block block = Registry.register(BuiltInRegistries.BLOCK, blockKey, factory.apply(BlockBehaviour.Properties.ofFullCopy(copyFrom).setId(blockKey)));
        ITEMS.add(Registry.register(BuiltInRegistries.ITEM, itemKey, new BlockItem(block, new Item.Properties().setId(itemKey))));
        return block;
    }

    public static void register() {
        pryuan05.pysift.item.SiftCreativeTabs.source(ModItems.BLOCKS_TAB_KEY, output -> ITEMS.forEach(output::accept));
        PySift.LOGGER.info("Registered void obsidian family ({} blocks)", ITEMS.size());
    }
}

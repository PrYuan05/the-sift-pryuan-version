package pryuan05.pysift.block;

import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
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
 * 雜色深色板岩（varied_dark_slate）的精簡深板岩式建材家族：
 * 磨製雜色深色板岩、裂紋雜色深色板岩磚、平滑雜色深色板岩，
 * 每種方塊皆附完整半磚／階梯／牆衍生（共 12 個新方塊，搭配原本 ModBlocks 的本體／磚／浮雕磚共 21 個方塊）。
 * 貼圖由 tools/worldgen/paint_varied_dark_slate.py 依 minecraft-texture-crafter 手繪，
 * 資源由 tools/worldgen/build_varied_dark_slate_family.py 從 26.3 原版深板岩／平滑石改寫產生。
 */
public final class VariedDarkSlateFamily {
    private static final List<Item> ITEMS = new ArrayList<>();

    public static final Block POLISHED_VARIED_DARK_SLATE = block("polished_varied_dark_slate", Block::new, Blocks.POLISHED_DEEPSLATE);
    public static final Block POLISHED_VARIED_DARK_SLATE_SLAB = block("polished_varied_dark_slate_slab", SlabBlock::new, Blocks.POLISHED_DEEPSLATE_SLAB);
    public static final Block POLISHED_VARIED_DARK_SLATE_STAIRS = block("polished_varied_dark_slate_stairs",
            p -> new StairBlock(POLISHED_VARIED_DARK_SLATE.defaultBlockState(), p), Blocks.POLISHED_DEEPSLATE_STAIRS);
    public static final Block POLISHED_VARIED_DARK_SLATE_WALL = block("polished_varied_dark_slate_wall", WallBlock::new, Blocks.POLISHED_DEEPSLATE_WALL);

    public static final Block CRACKED_VARIED_DARK_SLATE_BRICKS = block("cracked_varied_dark_slate_bricks", Block::new, Blocks.CRACKED_DEEPSLATE_BRICKS);
    public static final Block CRACKED_VARIED_DARK_SLATE_BRICK_SLAB = block("cracked_varied_dark_slate_brick_slab", SlabBlock::new, Blocks.DEEPSLATE_BRICK_SLAB);
    public static final Block CRACKED_VARIED_DARK_SLATE_BRICK_STAIRS = block("cracked_varied_dark_slate_brick_stairs",
            p -> new StairBlock(CRACKED_VARIED_DARK_SLATE_BRICKS.defaultBlockState(), p), Blocks.DEEPSLATE_BRICK_STAIRS);
    public static final Block CRACKED_VARIED_DARK_SLATE_BRICK_WALL = block("cracked_varied_dark_slate_brick_wall", WallBlock::new, Blocks.DEEPSLATE_BRICK_WALL);

    public static final Block SMOOTH_VARIED_DARK_SLATE = block("smooth_varied_dark_slate", Block::new, Blocks.SMOOTH_STONE);
    public static final Block SMOOTH_VARIED_DARK_SLATE_SLAB = block("smooth_varied_dark_slate_slab", SlabBlock::new, Blocks.SMOOTH_STONE_SLAB);
    public static final Block SMOOTH_VARIED_DARK_SLATE_STAIRS = block("smooth_varied_dark_slate_stairs",
            p -> new StairBlock(SMOOTH_VARIED_DARK_SLATE.defaultBlockState(), p), Blocks.DEEPSLATE_BRICK_STAIRS);
    public static final Block SMOOTH_VARIED_DARK_SLATE_WALL = block("smooth_varied_dark_slate_wall", WallBlock::new, Blocks.DEEPSLATE_BRICK_WALL);

    private VariedDarkSlateFamily() {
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
        PySift.LOGGER.info("Registered varied dark slate family ({} blocks)", ITEMS.size());
    }
}

package dev.livingfurniture.home;

import dev.livingfurniture.LivingFurniture;
import net.fabricmc.fabric.api.object.builder.v1.block.entity.FabricBlockEntityTypeBuilder;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LanternBlock;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockBehaviour.Properties;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.level.material.PushReaction;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Function;

/** Lights, shelves and things to keep things in. They come from the Stone Age Mod and keep their names from there, so that a world can move from one mod to the other. */
public class Home {
	public static final String ID = "flintfall";
	/** In the order of the creative tab. */
	public static final List<Block> ALL = new ArrayList<>();

	public static final Block BRASS_CHANDELIER = register("brass_chandelier", p -> new FixtureBlock(p, FixtureBlock.Hold.CEILING), light(15));
	public static final Block ANTLER_CHANDELIER = register("antler_chandelier", p -> new FixtureBlock(p, FixtureBlock.Hold.CEILING), light(15));
	public static final Block CANDLE_SCONCE = register("candle_sconce", p -> new FixtureBlock(p, FixtureBlock.Hold.WALL), light(12));
	public static final Block GLASS_LAMP = register("glass_lamp", p -> new FixtureBlock(p, FixtureBlock.Hold.FLOOR), light(15));
	public static final Block BRASS_LANTERN = register("brass_lantern", LanternBlock::new, Properties.of().mapColor(MapColor.GOLD).strength(2).sound(SoundType.LANTERN).noOcclusion().lightLevel(s -> 15).pushReaction(PushReaction.DESTROY));
	public static final Block OIL_LAMP = register("oil_lamp", OilLampBlock::new, Properties.of().mapColor(MapColor.TERRACOTTA_ORANGE).strength(0.2F).sound(SoundType.DECORATED_POT).noOcclusion().lightLevel(s -> 12));

	public static final Block SHELF = register("shelf", p -> new DisplayBlock(p, false), wood());
	public static final Block TOOL_RACK = register("tool_rack", p -> new DisplayBlock(p, true), wood());
	public static final Block CRATE = register("crate", CrateBlock::new, wood());
	public static final Block TRUNK = register("trunk", p -> new KeepBlock(p, 6, Block.box(1, 0, 1, 15, 14, 15)), wood());
	public static final Block REED_BASKET = register("reed_basket", p -> new KeepBlock(p, 1, Block.box(1, 0, 1, 15, 11, 15)), Properties.of().mapColor(MapColor.COLOR_YELLOW).strength(0.5F).sound(SoundType.GRASS).noOcclusion().ignitedByLava());
	public static final Block STORAGE_VESSEL = register("storage_vessel", p -> new KeepBlock(p, 3, Block.box(2, 0, 2, 14, 15, 14)), Properties.of().mapColor(MapColor.TERRACOTTA_ORANGE).strength(0.8F).sound(SoundType.DECORATED_POT).noOcclusion());
	/** By a name of ours: Living Seasons turns what it once called living_seasons:storage_pot into a barrel. */
	public static final Block STORAGE_POT = register(LivingFurniture.id("storage_pot"), PotBlock::new, Properties.of().mapColor(MapColor.TERRACOTTA_ORANGE).strength(1.25F, 3).sound(SoundType.DECORATED_POT).noOcclusion().pushReaction(PushReaction.BLOCK));
	/** Clay, before it was in the fire. */
	public static final Item RAW_POT = Items.registerItem(ResourceKey.create(Registries.ITEM, LivingFurniture.id("raw_storage_pot")), Item::new, new Item.Properties());

	public static final BlockEntityType<DisplayEntity> DISPLAY = Registry.register(BuiltInRegistries.BLOCK_ENTITY_TYPE, id("display"), FabricBlockEntityTypeBuilder.create(DisplayEntity::new, SHELF, TOOL_RACK).build());
	public static final BlockEntityType<CrateEntity> CRATES = Registry.register(BuiltInRegistries.BLOCK_ENTITY_TYPE, id("crate"), FabricBlockEntityTypeBuilder.create(CrateEntity::new, CRATE).build());
	public static final BlockEntityType<KeepEntity> KEEPS = Registry.register(BuiltInRegistries.BLOCK_ENTITY_TYPE, id("storage"), FabricBlockEntityTypeBuilder.create(KeepEntity::new, TRUNK, REED_BASKET, STORAGE_VESSEL).build());

	public static Identifier id(String name) {
		return Identifier.fromNamespaceAndPath(ID, name);
	}

	private static Properties light(int level) {
		return Properties.of().mapColor(MapColor.GOLD).strength(0.8F).sound(SoundType.LANTERN).noOcclusion().noCollision().lightLevel(s -> level);
	}

	private static Properties wood() {
		return Properties.of().mapColor(MapColor.WOOD).strength(1.2F).sound(SoundType.WOOD).noOcclusion().ignitedByLava();
	}

	private static Block register(String name, Function<Properties, Block> factory, Properties props) {
		return register(id(name), factory, props);
	}

	private static Block register(Identifier id, Function<Properties, Block> factory, Properties props) {
		Block b = Blocks.register(ResourceKey.create(Registries.BLOCK, id), factory, props);
		ALL.add(b);
		return b;
	}

	public static void init() {
		ALL.forEach(Items::registerBlock);
		CavePainting.init();
	}
}

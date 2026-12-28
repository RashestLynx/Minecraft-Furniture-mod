package dev.livingfurniture.cold;

import net.fabricmc.fabric.api.itemgroup.v1.ItemGroupEvents;
import net.fabricmc.fabric.api.object.builder.v1.block.entity.FabricBlockEntityTypeBuilder;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.item.CreativeModeTabs;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockBehaviour.Properties;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.level.material.PushReaction;

import java.util.function.Function;

/** The fridge, the freezer and the heater. They come from Living Seasons and keep their names from there, so that those in older worlds stay. */
public class Cold {
	public static final String ID = "living_seasons";

	private static final Properties COLD = Properties.of().mapColor(MapColor.QUARTZ).strength(2.5F, 6).sound(SoundType.IRON).noOcclusion()
		.lightLevel(s -> s.getValue(ColdBoxBlock.OPEN) ? 8 : 0).pushReaction(PushReaction.BLOCK);
	public static final Block FRIDGE = register("fridge", FridgeBlock::new, COLD);
	public static final Block FREEZER = register("freezer", FreezerBlock::new, COLD);
	public static final BlockEntityType<ColdBoxEntity> COLD_BOX = Registry.register(BuiltInRegistries.BLOCK_ENTITY_TYPE, id("cold_box"),
		FabricBlockEntityTypeBuilder.create(ColdBoxEntity::new, FRIDGE, FREEZER).build());

	public static final Block HEATER = register("heater", HeaterBlock::new, Properties.of().mapColor(MapColor.COLOR_GRAY).strength(2.5F, 6).sound(SoundType.IRON).noOcclusion()
		.lightLevel(s -> s.getValue(HeaterBlock.LIT) ? 14 : 0).pushReaction(PushReaction.BLOCK));
	public static final BlockEntityType<HeaterEntity> HEATER_ENTITY = Registry.register(BuiltInRegistries.BLOCK_ENTITY_TYPE, id("heater"),
		FabricBlockEntityTypeBuilder.create(HeaterEntity::new, HEATER).build());

	public static Identifier id(String name) {
		return Identifier.fromNamespaceAndPath(ID, name);
	}

	private static Block register(String name, Function<Properties, Block> factory, Properties props) {
		return Blocks.register(ResourceKey.create(Registries.BLOCK, id(name)), factory, props);
	}

	public static void init() {
		for (Block b : new Block[]{FRIDGE, FREEZER, HEATER}) Items.registerBlock(b);
		ItemGroupEvents.modifyEntriesEvent(CreativeModeTabs.FUNCTIONAL_BLOCKS).register(e -> {
			e.accept(FRIDGE);
			e.accept(FREEZER);
			e.accept(HEATER);
		});
	}
}

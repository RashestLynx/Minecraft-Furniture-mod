package dev.livingfurniture.test;

import dev.livingfurniture.home.CavePainting;
import dev.livingfurniture.home.CrateEntity;
import dev.livingfurniture.home.DisplayEntity;
import dev.livingfurniture.home.Home;
import dev.livingfurniture.LivingFurniture;
import net.fabricmc.fabric.api.client.gametest.v1.FabricClientGameTest;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestSingleplayerContext;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LanternBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;

import java.util.Set;
import java.util.function.Consumer;

/** Pictures of the lights, shelves and boxes in a real client. */
public class HomePictures implements FabricClientGameTest {
	private static final int Y = 100;

	private static void put(ServerLevel l, Block b, int x, int y, int z, Direction f) {
		BlockState s = b.defaultBlockState();
		if (s.hasProperty(BlockStateProperties.HORIZONTAL_FACING)) s = s.setValue(BlockStateProperties.HORIZONTAL_FACING, f);
		l.setBlockAndUpdate(new BlockPos(x, Y + y, z), s);
	}

	private static void fill(ServerLevel l, int x, int y, int z, Item... things) {
		BlockPos p = new BlockPos(x, Y + y, z);
		if (l.getBlockEntity(p) instanceof DisplayEntity d) for (int i = 0; i < things.length; i++) d.items.set(i, new ItemStack(things[i]));
		if (l.getBlockEntity(p) instanceof CrateEntity c) {
			c.kind = new ItemStack(things[0]);
			c.count = 640;
		}
		l.getBlockEntity(p).setChanged();
		l.sendBlockUpdated(p, l.getBlockState(p), l.getBlockState(p), Block.UPDATE_ALL);
	}

	private static void stand(ServerLevel l, double x, double y, double z, float yaw, float pitch) {
		l.players().getFirst().teleportTo(l, x, Y + y, z, Set.of(), yaw, pitch, true);
	}

	@Override
	public void runTest(ClientGameTestContext context) {
		context.runOnClient(mc -> {
			mc.options.renderDistance().set(3);
			mc.options.simulationDistance().set(5);
			mc.options.hideGui = true;
		});
		try (TestSingleplayerContext world = context.worldBuilder().create()) {
			Consumer<Consumer<ServerLevel>> server = run -> world.getServer().runOnServer(s -> run.accept(s.overworld()));
			server.accept(l -> {
				for (BlockPos p : BlockPos.betweenClosed(-1, Y, -3, 11, Y + 5, 6)) {
					boolean floor = p.getY() == Y, top = p.getY() == Y + 5, wall = p.getX() == -1 || p.getX() == 11 || p.getZ() == 6;
					l.setBlock(p, (floor ? Blocks.SPRUCE_PLANKS : top ? Blocks.STRIPPED_OAK_LOG : wall ? Blocks.SMOOTH_SANDSTONE : Blocks.AIR).defaultBlockState(), Block.UPDATE_CLIENTS);
				}
				Direction n = Direction.NORTH;
				put(l, Home.TRUNK, 0, 1, 5, n);
				put(l, Home.CRATE, 1, 1, 5, n);
				put(l, Home.CRATE, 2, 1, 5, n);
				put(l, Home.CRATE, 2, 2, 5, n);
				put(l, Home.STORAGE_VESSEL, 3, 1, 5, n);
				put(l, Home.REED_BASKET, 4, 1, 5, n);
				put(l, Home.SHELF, 5, 2, 5, n);
				put(l, Home.SHELF, 6, 2, 5, n);
				put(l, Home.TOOL_RACK, 8, 2, 5, n);
				put(l, Home.CANDLE_SCONCE, 7, 3, 5, n);
				put(l, Home.CANDLE_SCONCE, 4, 3, 5, n);
				Block table = BuiltInRegistries.BLOCK.getValue(LivingFurniture.id("oak_table"));
				for (int x = 5; x < 8; x++) put(l, table, x, 1, 3, n);
				for (int x = 5; x < 8; x++) {
					BlockPos p = new BlockPos(x, Y + 1, 3);
					l.setBlockAndUpdate(p, Block.updateFromNeighbourShapes(l.getBlockState(p), l, p));
				}
				put(l, Home.GLASS_LAMP, 5, 2, 3, n);
				put(l, Home.OIL_LAMP, 6, 2, 3, n);
				put(l, Home.BRASS_LANTERN, 7, 2, 3, n);
				l.setBlockAndUpdate(new BlockPos(9, Y + 4, 4), Home.BRASS_LANTERN.defaultBlockState().setValue(LanternBlock.HANGING, true));
				put(l, Home.BRASS_CHANDELIER, 3, 4, 3, n);
				put(l, Home.ANTLER_CHANDELIER, 6, 4, 3, n);
				put(l, Home.SHELF, 10, 2, 3, Direction.WEST);
				put(l, Home.STORAGE_POT, 0, 1, 3, Direction.EAST);
				l.setBlockAndUpdate(new BlockPos(0, Y + 1, 1), Home.STORAGE_POT.defaultBlockState().setValue(BlockStateProperties.OPEN, true));
				for (int i = 0; i < 8; i++) l.setBlockAndUpdate(new BlockPos(0, Y + 3 - i / 4, i % 4), CavePainting.BLOCK.defaultBlockState().setValue(BlockStateProperties.HORIZONTAL_FACING, Direction.EAST).setValue(CavePainting.DESIGN, i));
				fill(l, 1, 1, 5, Items.COBBLESTONE);
				fill(l, 2, 1, 5, Items.CARROT);
				fill(l, 2, 2, 5, Items.OAK_LOG);
				fill(l, 5, 2, 5, Items.APPLE, Items.BREAD, Items.POTION, Items.FLOWER_POT);
				fill(l, 6, 2, 5, Items.CLOCK, Items.BOOK, Items.SKELETON_SKULL, Items.LANTERN);
				fill(l, 8, 2, 5, Items.IRON_PICKAXE, Items.BOW, Items.DIAMOND_SWORD, Items.IRON_AXE);
				fill(l, 10, 2, 3, Items.APPLE, Items.BREAD, Items.GOLD_INGOT, Items.EMERALD);
				ServerPlayer p = l.players().getFirst();
				p.setGameMode(GameType.CREATIVE);
				p.getAbilities().flying = true;
				p.onUpdateAbilities();
				l.setDayTime(18000);
				stand(l, 5, 1.6, -2.4, 0, 8);
			});
			context.waitTicks(80);
			context.takeScreenshot("home");
			server.accept(l -> stand(l, 2.2, 1, 1.8, 5, 12));
			context.waitTicks(20);
			context.takeScreenshot("home_boxes");
			server.accept(l -> stand(l, 4, 1.2, 1.6, 90, 12));
			context.waitTicks(20);
			context.takeScreenshot("home_paintings");
			server.accept(l -> stand(l, 7, 1.6, 1, 0, 2));
			context.waitTicks(20);
			context.takeScreenshot("home_shelves");
			server.accept(l -> {
				ServerPlayer p = l.players().getFirst();
				int i = 0;
				for (Block b : Home.ALL) p.getInventory().setItem(i++, new ItemStack(b));
				p.getInventory().setItem(i++, new ItemStack(Home.RAW_POT));
				p.getInventory().setItem(i++, new ItemStack(CavePainting.PAINT));
				p.openMenu((net.minecraft.world.MenuProvider) l.getBlockEntity(new BlockPos(0, Y + 1, 5)));
			});
			context.runOnClient(mc -> mc.options.hideGui = false);
			context.waitTicks(20);
			context.takeScreenshot("home_items");
			context.runOnClient(mc -> mc.player.closeContainer());
		}
	}
}

package dev.livingfurniture.test;

import dev.livingfurniture.LivingFurniture;
import dev.livingfurniture.block.ModBlocks;
import net.fabricmc.fabric.api.client.gametest.v1.FabricClientGameTest;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestSingleplayerContext;
import net.fabricmc.fabric.api.client.gametest.v1.screenshot.TestScreenshotOptions;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;

import java.util.Set;
import java.util.function.Consumer;

/** Pictures of the patio furniture and the grills in a real client. */
public class PatioPictures implements FabricClientGameTest {
	private static final int Y = 100;

	private static BlockPos put(ServerLevel l, String name, int x, int z, Direction f) {
		BlockState s = BuiltInRegistries.BLOCK.getValue(LivingFurniture.id(name)).defaultBlockState();
		if (s.hasProperty(BlockStateProperties.HORIZONTAL_FACING)) s = s.setValue(BlockStateProperties.HORIZONTAL_FACING, f);
		BlockPos p = new BlockPos(x, Y + 1, z);
		if (s.hasProperty(BlockStateProperties.DOUBLE_BLOCK_HALF)) l.setBlock(p.above(), s.setValue(BlockStateProperties.DOUBLE_BLOCK_HALF, DoubleBlockHalf.UPPER), Block.UPDATE_CLIENTS);
		l.setBlock(p, s, Block.UPDATE_CLIENTS);
		return p;
	}

	private static void with(ServerLevel l, BlockPos p, net.minecraft.world.level.block.state.properties.BooleanProperty what, boolean on) {
		for (BlockPos q : new BlockPos[]{p, p.above()}) if (l.getBlockState(q).hasProperty(what)) l.setBlock(q, l.getBlockState(q).setValue(what, on), Block.UPDATE_CLIENTS);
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
				for (BlockPos p : BlockPos.betweenClosed(-14, Y, -7, 30, Y + 5, 12)) l.setBlock(p, (p.getY() == Y ? p.getX() < -1 || p.getX() > 16 || p.getZ() > 6 || p.getZ() < 0 ? Blocks.GRASS_BLOCK : Blocks.SMOOTH_SANDSTONE : p.getZ() == 8 && p.getY() < Y + 3 ? Blocks.OAK_LEAVES : Blocks.AIR).defaultBlockState(), Block.UPDATE_CLIENTS);
				Direction n = Direction.NORTH, s = Direction.SOUTH;
				// A set around a table.
				BlockPos a = put(l, "patio_table", 1, 3, n), b = put(l, "patio_table", 2, 3, n);
				l.setBlockAndUpdate(a, Block.updateFromNeighbourShapes(l.getBlockState(a), l, a));
				l.setBlockAndUpdate(b, Block.updateFromNeighbourShapes(l.getBlockState(b), l, b));
				put(l, "red_patio_chair", 1, 5, n);
				put(l, "blue_patio_chair", 2, 5, n);
				put(l, "lime_patio_chair", 0, 3, Direction.EAST);
				put(l, "white_patio_chair", 3, 3, Direction.WEST);
				put(l, "red_parasol", 3, 5, n);
				with(l, put(l, "yellow_parasol", 5, 6, n), BlockStateProperties.OPEN, false);
				// The grills: shut, burning, open.
				put(l, "kettle_grill", 6, 4, n);
				with(l, put(l, "kettle_grill", 7, 4, n), BlockStateProperties.LIT, true);
				BlockPos k = put(l, "kettle_grill", 8, 4, n);
				put(l, "grill", 9, 4, n);
				with(l, put(l, "grill", 10, 4, n), BlockStateProperties.LIT, true);
				BlockPos g = put(l, "grill", 11, 4, n);
				for (BlockPos p : new BlockPos[]{k, g}) {
					with(l, p, BlockStateProperties.LIT, true);
					with(l, p, BlockStateProperties.OPEN, true);
				}
				// Around the fire.
				put(l, "fire_pit", 13, 3, n);
				with(l, put(l, "fire_pit", 14, 5, n), BlockStateProperties.LIT, false);
				put(l, "oak_garden_chair", 13, 5, n);
				put(l, "cherry_garden_chair", 11, 2, Direction.EAST);
				put(l, "warped_garden_chair", 15, 3, Direction.WEST);
				ServerPlayer p = l.players().getFirst();
				p.setGameMode(GameType.CREATIVE);
				p.getAbilities().flying = true;
				p.onUpdateAbilities();
				l.setDayTime(6000);
				stand(l, 8, 2.6, -2.6, 0, 20);
			});
			context.waitTicks(80);
			context.takeScreenshot(TestScreenshotOptions.of("patio").withSize(1600, 900));
			server.accept(l -> stand(l, 1.6, 2.2, -1.2, 0, 22));
			context.waitTicks(20);
			context.takeScreenshot("patio_set");
			server.accept(l -> stand(l, 9, 1.8, 0.4, 0, 22));
			context.waitTicks(20);
			context.takeScreenshot("patio_grills");
			server.accept(l -> stand(l, 13.4, 1.8, 0, 0, 25));
			context.waitTicks(20);
			context.takeScreenshot("patio_fire");
			server.accept(l -> {
				ServerPlayer p = l.players().getFirst();
				int i = 0;
				for (String n : new String[]{"kettle_grill", "grill", "fire_pit", "patio_table", "red_patio_chair", "blue_patio_chair", "oak_garden_chair", "warped_garden_chair", "red_parasol", "yellow_parasol", "barbecue_ribs", "kebab", "grilled_salmon"})
					p.getInventory().setItem(i++, new ItemStack(BuiltInRegistries.ITEM.getValue(LivingFurniture.id(n))));
				p.openMenu((net.minecraft.world.MenuProvider) l.getBlockEntity(new BlockPos(9, Y + 1, 4)));
			});
			context.runOnClient(mc -> mc.options.hideGui = false);
			context.waitTicks(20);
			context.takeScreenshot("patio_items");
			context.runOnClient(mc -> mc.player.closeContainer());
		}
	}
}

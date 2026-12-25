package dev.livingfurniture.test;

import dev.livingfurniture.LivingFurniture;
import dev.livingfurniture.block.ModBlocks;
import dev.livingfurniture.block.SeatEntity;
import dev.livingfurniture.block.StorageBlock;
import dev.livingfurniture.block.StorageEntity;
import net.fabricmc.fabric.api.client.gametest.v1.FabricClientGameTest;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestSingleplayerContext;
import net.minecraft.client.CameraType;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;

import java.util.Set;
import java.util.function.Consumer;

/** Furnishes a room in a real client and takes pictures of it: ./gradlew runClientGameTest */
public class RoomTest implements FabricClientGameTest {
	private static final int Y = 100;

	private static void put(ServerLevel l, String name, int x, int y, int z, Direction f) {
		BlockState s = BuiltInRegistries.BLOCK.getValue(LivingFurniture.id(name)).defaultBlockState();
		if (s.hasProperty(BlockStateProperties.HORIZONTAL_FACING)) s = s.setValue(BlockStateProperties.HORIZONTAL_FACING, f);
		BlockPos p = new BlockPos(x, Y + y, z);
		l.setBlockAndUpdate(p, Block.updateFromNeighbourShapes(s, l, p));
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
				for (BlockPos p : BlockPos.betweenClosed(-1, Y, -4, 11, Y + 5, 8)) {
					boolean floor = p.getY() == Y, top = p.getY() == Y + 5, wall = p.getX() == -1 || p.getX() == 11 || p.getZ() == 8;
					l.setBlock(p, (floor ? Blocks.SPRUCE_PLANKS : top ? Blocks.STRIPPED_OAK_LOG : wall ? Blocks.SMOOTH_SANDSTONE : Blocks.AIR).defaultBlockState(), Block.UPDATE_CLIENTS);
				}
				Direction n = Direction.NORTH, e = Direction.EAST, s = Direction.SOUTH;
				put(l, "red_couch", 0, 1, 7, n);
				put(l, "red_couch", 1, 1, 7, n);
				put(l, "red_couch", 2, 1, 7, n);
				put(l, "red_couch", 0, 1, 6, e);
				put(l, "red_couch", 0, 1, 5, e);
				put(l, "spruce_coffee_table", 2, 1, 5, n);
				put(l, "dark_oak_nightstand", 3, 1, 7, n);
				put(l, "lamp", 3, 2, 7, n);
				for (int x = 5; x < 7; x++) {
					put(l, "oak_table", x, 1, 4, n);
					put(l, "oak_chair", x, 1, 5, n);
					put(l, "oak_chair", x, 1, 3, s);
				}
				put(l, "freezer", 6, 1, 7, n);
				put(l, "freezer", 7, 1, 7, n);
				BlockPos cold = new BlockPos(9, Y + 1, 7);
				BlockState fridge = ModBlocks.FRIDGE.defaultBlockState();
				l.setBlock(cold, fridge, Block.UPDATE_CLIENTS);
				ModBlocks.FRIDGE.setPlacedBy(l, cold, fridge, null, ItemStack.EMPTY);
				put(l, "blue_couch", 10, 1, 4, Direction.WEST);
				put(l, "golden_chandelier", 2, 4, 5, n);
				put(l, "iron_chandelier", 5, 4, 4, n);
				put(l, "copper_chandelier", 9, 4, 5, n);
				ServerPlayer p = l.players().getFirst();
				p.setGameMode(GameType.CREATIVE);
				p.getAbilities().flying = true;
				p.onUpdateAbilities();
				stand(l, 5.5, 1.6, -2.6, 0, 12);
			});
			context.waitTicks(80);
			context.takeScreenshot("room");
			server.accept(l -> {
				l.setDayTime(18000);
				for (BlockPos q : BlockPos.betweenClosed(0, Y + 2, 7, 10, Y + 2, 7)) if (l.getBlockState(q).is(ModBlocks.LAMP)) l.setBlock(q, l.getBlockState(q).setValue(dev.livingfurniture.block.LightBlock.LIT, false), Block.UPDATE_CLIENTS);
			});
			context.waitTicks(40);
			context.takeScreenshot("night");
			BlockPos corner = new BlockPos(10, Y + 1, 6);
			server.accept(l -> {
				int lit = l.getBrightness(net.minecraft.world.level.LightLayer.BLOCK, corner);
				if (lit < 8) throw new AssertionError("the corner is dark: " + lit);
				for (int[] c : new int[][]{{2, 5}, {5, 4}, {9, 5}}) {
					BlockPos at = new BlockPos(c[0], Y + 4, c[1]);
					l.getBlockState(at).useWithoutItem(l, l.players().getFirst(), new BlockHitResult(Vec3.atCenterOf(at), Direction.UP, at, false));
				}
			});
			context.waitTicks(40);
			context.takeScreenshot("off");
			server.accept(l -> {
				int left = l.getBrightness(net.minecraft.world.level.LightLayer.BLOCK, corner);
				System.out.println("[claim] corner after switching off: " + left);
				if (left != 0) throw new AssertionError("light stays behind: " + left);
				l.setDayTime(1000);
			});
			server.accept(l -> stand(l, 3, 1.4, 3.2, 40, 25));
			context.waitTicks(20);
			context.takeScreenshot("couch");
			server.accept(l -> {
				for (int x = 0; x < 11; x++) for (int y = 1; y < 3; y++) {
					BlockPos p = new BlockPos(x, Y + y, 7);
					BlockState b = l.getBlockState(p);
					if (!(b.getBlock() instanceof StorageBlock)) continue;
					l.setBlock(p, b.setValue(StorageBlock.OPEN, true), Block.UPDATE_CLIENTS);
					l.blockEvent(p, b.getBlock(), 1, 1);
				}
				stand(l, 6.5, 1.4, 5.9 - 4, -12, 20);
			});
			for (int i = 0; i < 4; i++) {
				context.waitTicks(3);
				context.takeScreenshot("swing" + i);
			}
			context.waitTicks(20);
			context.takeScreenshot("cold");
			// Sit down with a real click handler, and look from outside.
			server.accept(l -> {
				ServerPlayer p = l.players().getFirst();
				p.getAbilities().flying = false;
				p.onUpdateAbilities();
				BlockPos at = new BlockPos(1, Y + 1, 7);
				l.getBlockState(at).useWithoutItem(l, p, new BlockHitResult(Vec3.atCenterOf(at), Direction.UP, at, false));
				if (!(p.getVehicle() instanceof SeatEntity)) throw new AssertionError("not sitting");
				p.setYRot(180);
			});
			context.runOnClient(mc -> mc.options.setCameraType(CameraType.THIRD_PERSON_FRONT));
			context.waitTicks(20);
			context.runOnClient(mc -> {
				if (!(mc.player.getVehicle() instanceof SeatEntity)) throw new AssertionError("the client does not see the player sitting");
				mc.player.setYRot(180);
				mc.player.setXRot(10);
			});
			context.waitTicks(10);
			context.takeScreenshot("sitting");
			context.runOnClient(mc -> mc.options.setCameraType(CameraType.FIRST_PERSON));
			server.accept(l -> {
				ServerPlayer p = l.players().getFirst();
				p.stopRiding();
				int i = 0;
				for (String n : new String[]{"red_couch", "oak_chair", "oak_table", "birch_coffee_table", "cherry_nightstand", "lamp", "golden_chandelier", "fridge", "freezer"})
					p.getInventory().setItem(i++, new ItemStack(BuiltInRegistries.ITEM.getValue(LivingFurniture.id(n))));
				((StorageEntity) l.getBlockEntity(new BlockPos(9, Y + 1, 7))).setItem(0, new ItemStack(Items.BREAD, 5));
				stand(l, 5.5, 1.6, 1, 0, 60);
				p.openMenu(((StorageEntity) l.getBlockEntity(new BlockPos(9, Y + 1, 7))));
			});
			context.runOnClient(mc -> mc.options.hideGui = false);
			context.waitTicks(20);
			context.takeScreenshot("items");
			context.runOnClient(mc -> mc.player.closeContainer());
			// However long somebody looks inside, the door shuts behind them.
			server.accept(l -> {
				stand(l, 8, 1, 5, 0, 30);
				// Those were opened by hand for the pictures.
				for (BlockPos p : BlockPos.betweenClosed(0, Y + 1, 7, 10, Y + 2, 7)) if (l.getBlockState(p).getBlock() instanceof StorageBlock) l.setBlock(p, l.getBlockState(p).setValue(StorageBlock.OPEN, false), Block.UPDATE_CLIENTS);
			});
			context.waitTicks(20);
			for (int x : new int[]{9, 6, 7}) for (int look = 1; look < 9; look++) {
				BlockPos at = new BlockPos(x, Y + 1, 7);
				server.accept(l -> l.getBlockState(at).useWithoutItem(l, l.players().getFirst(), new BlockHitResult(Vec3.atCenterOf(at), Direction.UP, at, false)));
				context.waitTicks(look);
				server.accept(l -> {
					if (!l.getBlockState(at).getValue(StorageBlock.OPEN)) throw new AssertionError("not open: " + at);
				});
				context.runOnClient(mc -> mc.player.closeContainer());
				context.waitTicks(18);
				int ticks = look;
				server.accept(l -> {
					for (int i = 6; i < 10; i++) if (i != 8 && l.getBlockState(new BlockPos(i, Y + 1, 7)).getValue(StorageBlock.OPEN)) throw new AssertionError("stays open after " + ticks + " ticks: " + i);
				});
			}
			System.out.println("[claim] doors shut every time");
		}
	}
}

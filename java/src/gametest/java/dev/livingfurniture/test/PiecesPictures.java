package dev.livingfurniture.test;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonParser;
import dev.livingfurniture.LivingFurniture;
import dev.livingfurniture.decor.PieceBlock;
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
import net.minecraft.world.level.block.state.properties.Property;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;

import java.io.InputStreamReader;
import java.util.Map;
import java.util.Set;
import java.util.function.Consumer;

/** The furnished rooms of tools/scenes.py in a real client, and a night in one of the beds. */
public class PiecesPictures implements FabricClientGameTest {
	private static final int Y = 100, APART = 20;

	private static <T extends Comparable<T>> BlockState with(BlockState s, Property<T> p, String v) {
		return s.setValue(p, p.getValue(v).orElseThrow());
	}

	private static void build(ServerLevel l, JsonArray scenes) {
		for (int i = 0; i < scenes.size(); i++) {
			boolean out = Set.of("garden", "town").contains(scenes.get(i).getAsJsonArray().get(0).getAsString());
			for (BlockPos p : BlockPos.betweenClosed(-2, Y, -7, 16, Y + 6, 9)) {
				int y = p.getY() - Y;
				Block b = y == 0 ? out ? Blocks.GRASS_BLOCK : Blocks.OAK_PLANKS : p.getZ() == 8 && y < 6 ? out ? Blocks.BRICKS : Blocks.WHITE_CONCRETE : y == 6 && p.getZ() > -1 && !out ? Blocks.SMOOTH_QUARTZ : Blocks.AIR;
				l.setBlock(p.offset(i * APART, 0, 0), b.defaultBlockState(), Block.UPDATE_CLIENTS);
			}
			for (JsonElement e : scenes.get(i).getAsJsonArray().get(1).getAsJsonArray()) {
				JsonArray a = e.getAsJsonArray();
				BlockState s = BuiltInRegistries.BLOCK.getValue(LivingFurniture.id(a.get(0).getAsString())).defaultBlockState();
				if (s.hasProperty(BlockStateProperties.HORIZONTAL_FACING)) s = s.setValue(BlockStateProperties.HORIZONTAL_FACING, Direction.byName(a.get(4).getAsString()));
				for (Map.Entry<String, JsonElement> st : a.get(5).getAsJsonObject().entrySet()) s = with(s, s.getBlock().getStateDefinition().getProperty(st.getKey()), st.getValue().getAsString());
				BlockPos p = new BlockPos(a.get(1).getAsInt() + i * APART, Y + 1 + a.get(2).getAsInt(), a.get(3).getAsInt());
				if (s.getBlock() instanceof PieceBlock b && b.spec.mount != null && b.spec.mount.equals("ceiling")) l.setBlock(p.above(), Blocks.SMOOTH_QUARTZ.defaultBlockState(), Block.UPDATE_CLIENTS);
				l.setBlock(p, s, Block.UPDATE_ALL);
				if (s.getBlock() instanceof PieceBlock b) b.setPlacedBy(l, p, s, null, ItemStack.EMPTY);
				BlockState joined = Block.updateFromNeighbourShapes(l.getBlockState(p), l, p);
				if (joined.isAir()) throw new IllegalStateException(a + " does not stay");
				l.setBlock(p, joined, Block.UPDATE_ALL);
			}
		}
	}

	private static void stand(ServerLevel l, double x, double y, double z, float yaw, float pitch) {
		l.players().getFirst().teleportTo(l, x, Y + y, z, Set.of(), yaw, pitch, true);
	}

	@Override
	public void runTest(ClientGameTestContext context) {
		JsonArray scenes = JsonParser.parseReader(new InputStreamReader(PiecesPictures.class.getResourceAsStream("/pieces_scenes.json"))).getAsJsonArray();
		context.runOnClient(mc -> {
			mc.options.renderDistance().set(3);
			mc.options.simulationDistance().set(5);
			mc.options.hideGui = true;
		});
		try (TestSingleplayerContext world = context.worldBuilder().create()) {
			Consumer<Consumer<ServerLevel>> server = run -> world.getServer().runOnServer(s -> run.accept(s.overworld()));
			server.accept(l -> {
				ServerPlayer p = l.players().getFirst();
				p.setGameMode(GameType.CREATIVE);
				p.getAbilities().flying = true;
				p.onUpdateAbilities();
				l.setDayTime(3500);
				stand(l, 70, 3, -5, 0, 14);
			});
			context.waitTicks(30);
			server.accept(l -> build(l, scenes));
			for (int i = 0; i < scenes.size(); i++) {
				int x = i * APART;
				server.accept(l -> stand(l, x + 7.8, 2.1, -1.3, 0, 13));
				context.waitTicks(40);
				context.takeScreenshot(TestScreenshotOptions.of("set_" + scenes.get(i).getAsJsonArray().get(0).getAsString()).withSize(1600, 900));
			}
			// A night in the lower bunk, and a click on the clock.
			BlockPos bed = new BlockPos(APART + 5, Y + 1, 6);
			server.accept(l -> {
				ServerPlayer p = l.players().getFirst();
				p.setGameMode(GameType.SURVIVAL);
				// The game only skips the night where time goes by.
				l.getServer().getCommands().performPrefixedCommand(l.getServer().createCommandSourceStack(), "gamerule advance_time true");
				l.setDayTime(14000);
				stand(l, APART + 4.4, 1, 5.5, -90, 30);
			});
			context.waitTicks(30);
			server.accept(l -> {
				ServerPlayer p = l.players().getFirst();
				l.getBlockState(bed).useWithoutItem(l, p, new BlockHitResult(Vec3.atCenterOf(bed), Direction.UP, bed, false));
				if (!p.isSleeping()) throw new IllegalStateException("nobody sleeps in the bunk bed: " + l.getBlockState(bed) + " " + l.getDayTime());
			});
			context.runOnClient(mc -> mc.options.setCameraType(net.minecraft.client.CameraType.THIRD_PERSON_BACK));
			context.waitTicks(25);
			context.takeScreenshot("asleep");
			context.waitTicks(110);
			context.runOnClient(mc -> mc.options.setCameraType(net.minecraft.client.CameraType.FIRST_PERSON));
			server.accept(l -> {
				ServerPlayer p = l.players().getFirst();
				if (p.isSleeping() || l.getDayTime() % 24000 > 2000) throw new IllegalStateException("the night did not pass: " + l.getDayTime());
				if (p.getRespawnConfig() == null || !p.getRespawnConfig().forced()) throw new IllegalStateException("one does not come back to the bed: " + p.getRespawnConfig());
				if (p.position().distanceTo(Vec3.atCenterOf(bed)) > 3) throw new IllegalStateException("woke up far away: " + p.position());
			});
			context.waitTicks(10);
			context.takeScreenshot("awake");
			context.runOnClient(mc -> mc.options.hideGui = false);
			for (int page = 0; page < 3; page++) {
				int from = page * 27;
				server.accept(l -> {
					ServerPlayer p = l.players().getFirst();
					var box = new net.minecraft.world.SimpleContainer(54);
					Set<String> kinds = new java.util.LinkedHashSet<>();
					int n = 0;
					for (Block b : dev.livingfurniture.decor.Pieces.ALL) if (kinds.add(((PieceBlock) b).spec.kind) && kinds.size() > from * 2 && n < 54) box.setItem(n++, new ItemStack(b));
					p.openMenu(new net.minecraft.world.SimpleMenuProvider((id, inv, who) -> net.minecraft.world.inventory.ChestMenu.sixRows(id, inv, box), net.minecraft.network.chat.Component.literal("Items")));
				});
				if (from * 2 > 77) break;
				context.waitTicks(10);
				context.takeScreenshot("items_" + page);
			}
			context.runOnClient(mc -> mc.player.closeContainer());
		}
	}
}

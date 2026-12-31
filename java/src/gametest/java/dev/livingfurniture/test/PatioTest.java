package dev.livingfurniture.test;

import dev.livingfurniture.LivingFurniture;
import dev.livingfurniture.block.*;
import net.fabricmc.fabric.api.gametest.v1.GameTest;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.PipeBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;

/** Patio furniture and grills. */
public class PatioTest {
	private static Block block(String name) {
		return BuiltInRegistries.BLOCK.getValue(LivingFurniture.id(name));
	}

	private static void check(GameTestHelper helper, boolean ok, String claim, Object seen) {
		if (!ok) throw helper.assertionException(Component.literal("FAILED: " + claim + ", but: " + seen));
	}

	private static BlockPos room(GameTestHelper helper) {
		BlockPos mid = helper.absolutePos(new BlockPos(3, 2, 3));
		for (BlockPos p : BlockPos.betweenClosed(mid.offset(-2, -1, -2), mid.offset(2, 4, 2))) helper.getLevel().setBlockAndUpdate(p, (p.getY() < mid.getY() ? Blocks.STONE : Blocks.AIR).defaultBlockState());
		return mid;
	}

	private static BlockState put(ServerLevel level, Player player, Block b, BlockPos at) {
		ItemStack one = new ItemStack(b);
		player.setItemInHand(InteractionHand.MAIN_HAND, one);
		((net.minecraft.world.item.BlockItem) one.getItem()).place(new BlockPlaceContext(player, InteractionHand.MAIN_HAND, one, new BlockHitResult(Vec3.atBottomCenterOf(at), Direction.UP, at.below(), false)));
		player.setItemInHand(InteractionHand.MAIN_HAND, ItemStack.EMPTY);
		return level.getBlockState(at);
	}

	private static void click(ServerLevel level, Player player, BlockPos at) {
		level.getBlockState(at).useWithoutItem(level, player, new BlockHitResult(Vec3.atCenterOf(at), Direction.UP, at, false));
	}

	@GameTest
	public void parasolFolds(GameTestHelper helper) {
		ServerLevel level = helper.getLevel();
		Player player = helper.makeMockPlayer(GameType.SURVIVAL);
		BlockPos at = room(helper), up = at.above();
		Block red = block("red_parasol");
		check(helper, put(level, player, red, at).is(red) && level.getBlockState(up).is(red) && level.getBlockState(up).getValue(ParasolBlock.OPEN), "it stands open and is two blocks tall", level.getBlockState(up));
		click(level, player, at);
		check(helper, !level.getBlockState(up).getValue(ParasolBlock.OPEN) && !level.getBlockState(at).getValue(ParasolBlock.OPEN), "a click below folds it", level.getBlockState(up));
		click(level, player, up);
		check(helper, level.getBlockState(up).getValue(ParasolBlock.OPEN) && level.getBlockState(at).getValue(ParasolBlock.OPEN), "a click above opens it", level.getBlockState(at));
		level.destroyBlock(up, false);
		check(helper, level.getBlockState(at).isAir(), "it goes as a whole", level.getBlockState(at));
		level.setBlockAndUpdate(up, Blocks.STONE.defaultBlockState());
		check(helper, put(level, player, red, at).isAir(), "it needs two blocks of room", level.getBlockState(at));
		helper.succeed();
	}

	@GameTest
	public void chairsAndTables(GameTestHelper helper) {
		ServerLevel level = helper.getLevel();
		Player player = helper.makeMockPlayer(GameType.SURVIVAL);
		BlockPos at = room(helper);
		put(level, player, block("red_patio_chair"), at);
		BlockState was = level.getBlockState(at);
		ItemStack dye = new ItemStack(Items.LIME_DYE, 2);
		player.setItemInHand(InteractionHand.MAIN_HAND, dye);
		was.useItemOn(dye, level, player, InteractionHand.MAIN_HAND, new BlockHitResult(Vec3.atCenterOf(at), Direction.UP, at, false));
		check(helper, level.getBlockState(at).is(block("lime_patio_chair")) && dye.getCount() == 1 && level.getBlockState(at).getValue(PlainSeatBlock.FACING) == was.getValue(PlainSeatBlock.FACING), "a dye colors the cushion", level.getBlockState(at));
		player.setItemInHand(InteractionHand.MAIN_HAND, ItemStack.EMPTY);
		for (String n : new String[]{"lime_patio_chair", "oak_garden_chair"}) {
			level.setBlockAndUpdate(at, block(n).defaultBlockState());
			Player guest = helper.makeMockPlayer(GameType.SURVIVAL);
			click(level, guest, at);
			check(helper, guest.getVehicle() instanceof SeatEntity, "one can sit on " + n, guest.getVehicle());
			// The seat would go by itself within a moment.
			guest.getVehicle().discard();
			level.setBlockAndUpdate(at, Blocks.AIR.defaultBlockState());
		}
		put(level, player, ModBlocks.PATIO_TABLE, at);
		put(level, player, ModBlocks.PATIO_TABLE, at.east());
		check(helper, level.getBlockState(at).getValue(PipeBlock.EAST) && level.getBlockState(at.east()).getValue(PipeBlock.WEST), "patio tables join", level.getBlockState(at));
		helper.succeed();
	}

	@GameTest
	public void firePitLights(GameTestHelper helper) {
		ServerLevel level = helper.getLevel();
		Player player = helper.makeMockPlayer(GameType.SURVIVAL);
		BlockPos at = room(helper);
		check(helper, put(level, player, ModBlocks.FIRE_PIT, at).getLightEmission() == 15, "it burns", level.getBlockState(at));
		click(level, player, at);
		check(helper, level.getBlockState(at).getLightEmission() == 0, "a click puts it out", level.getBlockState(at));
		click(level, player, at);
		check(helper, level.getBlockState(at).getLightEmission() == 15, "and lights it", level.getBlockState(at));
		helper.succeed();
	}

	@GameTest(maxTicks = 300)
	public void grillsCook(GameTestHelper helper) {
		ServerLevel level = helper.getLevel();
		Player player = helper.makeMockPlayer(GameType.SURVIVAL);
		BlockPos at = room(helper);
		Item ribs = BuiltInRegistries.ITEM.getValue(LivingFurniture.id("barbecue_ribs"));
		BlockPos[] all = {at.west(), at.east()};
		Block[] kinds = {ModBlocks.KETTLE_GRILL, ModBlocks.GRILL};
		for (int i = 0; i < 2; i++) {
			put(level, player, kinds[i], all[i]);
			StoveEntity g = (StoveEntity) level.getBlockEntity(all[i]);
			g.setItem(0, new ItemStack(Items.PORKCHOP, 2));
			g.setItem(1, new ItemStack(Items.SUGAR));
			g.setItem(2, new ItemStack(Items.CHARCOAL));
			g.setItem(3, new ItemStack(Items.BEEF));
		}
		helper.runAfterDelay(50, () -> {
			for (BlockPos p : all) check(helper, level.getBlockState(p).getValue(StoveBlock.LIT) && level.getBlockState(p).getLightEmission() == 10, "the grill burns", level.getBlockState(p));
		});
		helper.runAfterDelay(260, () -> {
			for (BlockPos p : all) {
				StoveEntity g = (StoveEntity) level.getBlockEntity(p);
				check(helper, g.countItem(ribs) == 1 && g.countItem(Items.COOKED_BEEF) == 1 && g.countItem(Items.CHARCOAL) == 0, "ribs and a steak come off the grill", g.getItem(0) + " " + g.getItem(1) + " " + g.getItem(2) + " " + g.getItem(3));
				check(helper, !level.getBlockState(p).getValue(StoveBlock.LIT), "and it goes out", level.getBlockState(p));
			}
			helper.succeed();
		});
	}
}

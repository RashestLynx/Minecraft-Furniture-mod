package dev.livingfurniture.test;

import dev.livingfurniture.cold.*;
import dev.livingseasons.world.Links;
import net.fabricmc.fabric.api.event.player.UseBlockCallback;
import net.fabricmc.fabric.api.gametest.v1.GameTest;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.network.chat.Component;
import net.minecraft.world.*;
import net.minecraft.world.inventory.ChestMenu;
import net.minecraft.world.item.*;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.item.crafting.CraftingInput;
import net.minecraft.world.item.crafting.RecipeType;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.ChestBlock;
import net.minecraft.world.level.block.state.properties.ChestType;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import java.util.*;
import net.fabricmc.fabric.api.event.player.UseEntityCallback;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.CampfireBlock;
import net.minecraft.world.level.block.SweetBerryBushBlock;
import java.util.ArrayList;
import java.util.List;

/** The fridge, the freezer and the heater. */
public class ColdTest {
	private final List<String> wrong = new ArrayList<>();

	private void check(boolean ok, String claim, Object seen) {
		if (!ok) wrong.add(claim);
		System.out.println((ok ? "[claim ok]   " : "[claim FAIL] ") + claim + "  (" + seen + ")");
	}

	private void done(GameTestHelper helper) {
		if (wrong.isEmpty()) helper.succeed();
		else helper.fail(Component.literal(wrong.toString()));
	}

	/** The door swings for half a second before the box is shut. Somebody opening it meanwhile keeps it open. */
	@GameTest(maxTicks = 100)
	public void doorsSwing(GameTestHelper helper) {
		var level = helper.getLevel();
		var player = helper.makeMockPlayer(GameType.SURVIVAL);
		BlockPos at = helper.absolutePos(new BlockPos(1, 2, 1)), a = helper.absolutePos(new BlockPos(3, 2, 3)), b = a.east();
		level.setBlockAndUpdate(at, Cold.FRIDGE.defaultBlockState());
		level.setBlockAndUpdate(at.above(), Cold.FRIDGE.defaultBlockState().setValue(net.minecraft.world.level.block.state.properties.BlockStateProperties.DOUBLE_BLOCK_HALF, net.minecraft.world.level.block.state.properties.DoubleBlockHalf.UPPER));
		level.setBlockAndUpdate(a, Cold.FREEZER.defaultBlockState().setValue(FreezerBlock.TYPE, ChestType.LEFT));
		level.setBlockAndUpdate(b, Cold.FREEZER.defaultBlockState().setValue(FreezerBlock.TYPE, ChestType.RIGHT));
		List<BlockPos> all = List.of(at, at.above(), a, b);
		java.util.function.IntSupplier open = () -> (int) all.stream().filter(p -> level.getBlockState(p).getValue(ColdBoxBlock.OPEN)).count();
		var fridge = (ColdBoxEntity) level.getBlockEntity(at);
		Container big = new CompoundContainer((ColdBoxEntity) level.getBlockEntity(b), (ColdBoxEntity) level.getBlockEntity(a));
		List<String> bad = new ArrayList<>();
		java.util.function.BiConsumer<String, Integer> want = (t, n) -> {
			int is = open.getAsInt();
			System.out.println((is == n ? "[claim ok]   " : "[claim FAIL] ") + t + "  (" + is + " of 4 open)");
			if (is != n) bad.add(t);
		};
		fridge.startOpen(player);
		big.startOpen(player);
		want.accept("all four blocks open", 4);
		fridge.stopOpen(player);
		big.stopOpen(player);
		want.accept("shutting takes a moment", 4);
		helper.runAfterDelay(6, () -> {
			want.accept("still swinging", 4);
			fridge.startOpen(player);
		});
		helper.runAfterDelay(9, () -> fridge.stopOpen(player));
		helper.runAfterDelay(14, () -> want.accept("the freezer has shut, the fridge was opened again", 2));
		helper.runAfterDelay(24, () -> {
			want.accept("all shut", 0);
			if (bad.isEmpty()) helper.succeed();
			else helper.fail(Component.literal(bad.toString()));
		});
	}

	@GameTest
	public void twoFreezersMakeALargeOne(GameTestHelper helper) {
			var level = helper.getLevel();
			var player = helper.makeMockPlayer(GameType.SURVIVAL);
			int n = 0;
			for (Direction facing : List.of(Direction.NORTH, Direction.EAST, Direction.SOUTH, Direction.WEST)) for (boolean second : new boolean[]{true, false}) {
				// The second one goes to either side of the first.
				BlockPos a = helper.absolutePos(new BlockPos(2, 2, 2)), b = a.relative(second ? facing.getClockWise() : facing.getCounterClockWise());
				for (BlockPos p : BlockPos.betweenClosed(a.offset(-2, 0, -2), a.offset(2, 1, 2))) level.setBlockAndUpdate(p, Blocks.AIR.defaultBlockState());
				level.getEntitiesOfClass(net.minecraft.world.entity.item.ItemEntity.class, new net.minecraft.world.phys.AABB(a).inflate(3)).forEach(e -> e.discard());
				for (BlockPos p : List.of(a, b)) {
					level.setBlockAndUpdate(p.below(), Blocks.STONE.defaultBlockState());
					player.setYRot(facing.getOpposite().toYRot());
					ItemStack one = new ItemStack(Cold.FREEZER);
					one.useOn(new UseOnContext(level, player, InteractionHand.MAIN_HAND, one, new BlockHitResult(Vec3.atCenterOf(p.below()).add(0, 0.5, 0), Direction.UP, p.below(), false)));
				}
				var sa = level.getBlockState(a);
				var sb = level.getBlockState(b);
				check(sa.is(Cold.FREEZER) && sb.is(Cold.FREEZER) && sa.getValue(FreezerBlock.TYPE) == (second ? ChestType.LEFT : ChestType.RIGHT) && sb.getValue(FreezerBlock.TYPE) == sa.getValue(FreezerBlock.TYPE).getOpposite(), "they join, facing " + facing, sa.getValue(FreezerBlock.TYPE) + " + " + sb.getValue(FreezerBlock.TYPE));
				if (n++ > 1) continue;
				var menu = ((FreezerBlock) Cold.FREEZER).menu(sa, level, a, (ColdBoxEntity) level.getBlockEntity(a)).createMenu(1, player.getInventory(), player);
				Container all = ((ChestMenu) menu).getContainer();
				check(all.getContainerSize() == 54, "54 slots", all.getContainerSize());
				check(level.getBlockState(a).getValue(ColdBoxBlock.OPEN) && level.getBlockState(b).getValue(ColdBoxBlock.OPEN), "the lid opens in one piece", "");
				all.setItem(0, new ItemStack(Items.BREAD, 5));
				all.setItem(53, new ItemStack(Items.BREAD, 7));
				menu.removed(player);
				// Half of it is taken down.
				int kept = ((Container) level.getBlockEntity(a)).countItem(Items.BREAD);
				level.destroyBlock(b, true);
				check(level.getBlockState(a).getValue(FreezerBlock.TYPE) == ChestType.SINGLE && ((Container) level.getBlockEntity(a)).countItem(Items.BREAD) == kept && kept > 0, "the other half stays, with its food", kept);
				var fell = level.getEntitiesOfClass(net.minecraft.world.entity.item.ItemEntity.class, new net.minecraft.world.phys.AABB(b).inflate(1.5));
				var bread = fell.stream().map(e -> e.getItem()).filter(s -> s.is(Items.BREAD)).toList();
				check(bread.stream().mapToInt(ItemStack::getCount).sum() == 12 - kept, "and the rest falls out", bread);
				fell.forEach(e -> e.discard());
			}
		done(helper);
	}

	@GameTest
	public void heaters(GameTestHelper helper) {
		var level = helper.getLevel();
		var player = helper.makeMockPlayer(GameType.SURVIVAL);
		BlockPos at = helper.absolutePos(new BlockPos(2, 2, 2));
		for (BlockPos p : BlockPos.betweenClosed(at.offset(-2, 0, -2), at.offset(3, 4, 3))) level.setBlockAndUpdate(p, Blocks.AIR.defaultBlockState());
		BlockPos stove = at.south();
		level.setBlockAndUpdate(stove, Cold.HEATER.defaultBlockState());
		level.setBlockAndUpdate(stove.above(3), Blocks.GLASS.defaultBlockState());
		var heater = (HeaterEntity) level.getBlockEntity(stove);
		var on = new BlockHitResult(Vec3.atCenterOf(stove), Direction.UP, stove, false);
		java.util.function.BooleanSupplier lit = () -> level.getBlockState(stove).getValue(HeaterBlock.LIT);
		java.util.function.Consumer<ItemStack> use = held -> {
			player.setItemInHand(InteractionHand.MAIN_HAND, held);
			if (held.isEmpty()) level.getBlockState(stove).useWithoutItem(level, player, on);
			else level.getBlockState(stove).useItemOn(held, level, player, InteractionHand.MAIN_HAND, on);
		};
		use.accept(ItemStack.EMPTY);
		check(!lit.getAsBoolean(), "an empty heater stays off", "");
		ItemStack coal = new ItemStack(Items.COAL, 12);
		for (int i = 0; i < 12; i++) use.accept(coal);
		check(lit.getAsBoolean() && coal.getCount() == 3 && heater.fuel() == 9 * 24000, "coal lights a heater, and nine fit", coal + ", " + heater.fuel());
		var ticker = level.getBlockState(stove).getTicker(level, Cold.HEATER_ENTITY);
		for (int i = 0; i < 10; i++) ticker.tick(level, stove, level.getBlockState(stove), heater);
		check(heater.fuel() == 9 * 24000 - 10, "and burns", heater.fuel());
		Links.TOLD.clear();
		HeaterEntity.glow(level, stove);
		check(Links.TOLD.equals(List.of("one " + stove.toShortString())), "and tells the seasons", Links.TOLD);
		level.setBlockAndUpdate(stove.above(3), Blocks.AIR.defaultBlockState());
		use.accept(ItemStack.EMPTY);
		check(!lit.getAsBoolean() && heater.fuel() == 9 * 24000 - 10, "an empty hand turns it off and keeps the fuel", heater.fuel());
		level.setBlockAndUpdate(stove, Blocks.AIR.defaultBlockState());
		int fell = level.getEntitiesOfClass(net.minecraft.world.entity.item.ItemEntity.class, new net.minecraft.world.phys.AABB(stove).inflate(2)).stream().filter(e -> e.getItem().is(Items.COAL)).mapToInt(e -> e.getItem().getCount()).sum();
		check(fell == 8, "taken away, its unburned coal falls out", fell);

		var type = HeaterBlock.TYPE;
		var single = net.minecraft.world.level.block.state.properties.ChestType.SINGLE;
		BlockPos mate = stove.east();
		level.setBlockAndUpdate(stove, Cold.HEATER.defaultBlockState());
		use.accept(new ItemStack(Items.COAL, 1));
		level.setBlockAndUpdate(stove.above(3), Blocks.GLASS.defaultBlockState());
		var place = new net.minecraft.world.item.context.BlockPlaceContext(level, player, InteractionHand.MAIN_HAND, new ItemStack(Cold.HEATER), new BlockHitResult(Vec3.atCenterOf(mate), Direction.UP, mate, false)) {
			@Override
			public Direction getHorizontalDirection() {
				return Direction.SOUTH;
			}

			@Override
			public BlockPos getClickedPos() {
				return mate;
			}
		};
		level.setBlockAndUpdate(mate, Cold.HEATER.getStateForPlacement(place));
		var second = (HeaterEntity) level.getBlockEntity(mate);
		var first = (HeaterEntity) level.getBlockEntity(stove);
		check(level.getBlockState(stove).getValue(type) == level.getBlockState(mate).getValue(type).getOpposite() && level.getBlockState(mate).getValue(type) != single && level.getBlockState(mate).getValue(HeaterBlock.LIT), "two side by side join, and the new one burns too", level.getBlockState(stove) + " " + level.getBlockState(mate));
		for (BlockPos p : List.of(mate, stove)) level.getBlockState(p).getTicker(level, Cold.HEATER_ENTITY).tick(level, p, level.getBlockState(p), p == mate ? second : first);
		check(first.fuel() + second.fuel() == 24000 - 2 && second.fuel() > 11000 && first.lasts() == 11999, "they share the coal", first.fuel() + " + " + second.fuel());
		Links.TOLD.clear();
		HeaterEntity.glow(level, mate);
		check(Links.TOLD.equals(List.of("long " + mate.toShortString())), "and tell the seasons that they are two", Links.TOLD);
		ItemStack lots = new ItemStack(Items.COAL, 20);
		for (int i = 0; i < 20; i++) use.accept(lots);
		check(lots.getCount() == 2, "and hold 18 coals", lots);
		use.accept(ItemStack.EMPTY);
		check(!lit.getAsBoolean() && !level.getBlockState(mate).getValue(HeaterBlock.LIT), "one click turns both off", "");
		level.setBlockAndUpdate(mate, Blocks.AIR.defaultBlockState());
		check(level.getBlockState(stove).getValue(type) == single && first.fuel() > 24000, "one taken away leaves a single one with its own coal", first.fuel());
		level.setBlockAndUpdate(stove, Blocks.AIR.defaultBlockState());
		level.setBlockAndUpdate(stove.above(3), Blocks.AIR.defaultBlockState());
		done(helper);
	}
}

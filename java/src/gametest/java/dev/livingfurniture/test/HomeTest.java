package dev.livingfurniture.test;

import dev.livingfurniture.block.StorageEntity;
import dev.livingfurniture.home.CavePainting;
import dev.livingfurniture.home.CrateEntity;
import dev.livingfurniture.home.DisplayEntity;
import dev.livingfurniture.home.Home;
import dev.livingfurniture.home.KeepEntity;
import net.fabricmc.fabric.api.gametest.v1.GameTest;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.component.DataComponents;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.item.crafting.CraftingInput;
import net.minecraft.world.item.crafting.RecipeType;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/** The lights, shelves and boxes that came from the Stone Age Mod. */
public class HomeTest {
	private final List<String> wrong = new ArrayList<>();

	private void check(boolean ok, String claim, Object seen) {
		if (!ok) wrong.add(claim + " (" + seen + ")");
		System.out.println((ok ? "[claim ok]   " : "[claim FAIL] ") + claim + "  (" + seen + ")");
	}

	private void done(GameTestHelper helper) {
		if (wrong.isEmpty()) helper.succeed();
		else helper.fail(Component.literal(wrong.toString()));
	}

	/** Air with a stone floor. */
	private static BlockPos room(GameTestHelper helper) {
		BlockPos mid = helper.absolutePos(new BlockPos(3, 2, 3));
		ServerLevel level = helper.getLevel();
		for (BlockPos p : BlockPos.betweenClosed(mid.offset(-3, -1, -3), mid.offset(3, 3, 3))) level.setBlock(p, (p.getY() < mid.getY() ? Blocks.STONE : Blocks.AIR).defaultBlockState(), Block.UPDATE_CLIENTS);
		sweep(level, mid);
		return mid;
	}

	private static void sweep(ServerLevel level, BlockPos at) {
		level.getEntitiesOfClass(ItemEntity.class, new AABB(at).inflate(4)).forEach(e -> e.discard());
	}

	private static Map<Item, Integer> fallen(ServerLevel level, BlockPos at) {
		Map<Item, Integer> all = new HashMap<>();
		for (ItemEntity e : level.getEntitiesOfClass(ItemEntity.class, new AABB(at).inflate(3))) all.merge(e.getItem().getItem(), e.getItem().getCount(), Integer::sum);
		return all;
	}

	/** Clicks this face of `on` with the block in hand. */
	private static void place(ServerLevel level, Player player, Block b, BlockPos on, Direction face) {
		player.setXRot(0);
		ItemStack one = new ItemStack(b);
		player.setItemInHand(InteractionHand.MAIN_HAND, one);
		one.useOn(new UseOnContext(level, player, InteractionHand.MAIN_HAND, one, new BlockHitResult(Vec3.atCenterOf(on).relative(face, 0.5), face, on, false)));
		player.setItemInHand(InteractionHand.MAIN_HAND, ItemStack.EMPTY);
	}

	private static void click(ServerLevel level, Player player, BlockPos at, Vec3 where) {
		BlockHitResult hit = new BlockHitResult(where, Direction.UP, at, false);
		BlockState s = level.getBlockState(at);
		if (!s.useItemOn(player.getMainHandItem(), level, player, InteractionHand.MAIN_HAND, hit).consumesAction()) s.useWithoutItem(level, player, hit);
	}

	private static ItemStack craft(ServerLevel level, String pattern, Map<Character, Item> key) {
		String[] rows = pattern.split("/");
		List<ItemStack> grid = new ArrayList<>();
		for (String row : rows) for (char c : row.toCharArray()) grid.add(c == ' ' ? ItemStack.EMPTY : new ItemStack(key.get(c)));
		CraftingInput in = CraftingInput.of(rows[0].length(), rows.length, grid);
		return level.recipeAccess().getRecipeFor(RecipeType.CRAFTING, in, level).map(r -> r.value().assemble(in, level.registryAccess())).orElse(ItemStack.EMPTY);
	}

	@GameTest
	public void allCanBeCrafted(GameTestHelper helper) {
		ServerLevel level = helper.getLevel();
		Item copper = Items.COPPER_INGOT, gold = Items.GOLD_INGOT, candle = Items.CANDLE, stick = Items.STICK, slab = Items.BIRCH_SLAB, planks = Items.CHERRY_PLANKS;
		Map<Block, ItemStack> made = new HashMap<>();
		made.put(Home.BRASS_CHANDELIER, craft(level, "CPC/PGP/CPC", Map.of('C', candle, 'P', copper, 'G', gold)));
		made.put(Home.ANTLER_CHANDELIER, craft(level, "CSC/BBB/C C", Map.of('C', candle, 'S', Items.STRING, 'B', Items.BONE)));
		made.put(Home.CANDLE_SCONCE, craft(level, "C/P", Map.of('C', candle, 'P', copper)));
		made.put(Home.GLASS_LAMP, craft(level, "G/C/P", Map.of('G', Items.GLASS, 'C', candle, 'P', copper)));
		made.put(Home.BRASS_LANTERN, craft(level, " G /PTP/ P ", Map.of('G', gold, 'P', copper, 'T', Items.TORCH)));
		made.put(Home.OIL_LAMP, craft(level, "T /BB", Map.of('T', Items.TORCH, 'B', Items.BRICK)));
		made.put(Home.SHELF, craft(level, "SSS/   /SSS", Map.of('S', slab)));
		made.put(Home.TOOL_RACK, craft(level, "SSS/TTT", Map.of('S', slab, 'T', stick)));
		made.put(Home.TRUNK, craft(level, "PCP/P P/PCP", Map.of('P', planks, 'C', copper)));
		made.put(Home.CRATE, craft(level, "TPT/P P/TPT", Map.of('P', planks, 'T', stick)));
		made.put(Home.REED_BASKET, craft(level, "R R/RRR", Map.of('R', Items.SUGAR_CANE)));
		made.put(Home.STORAGE_VESSEL, craft(level, "B B/B B/BBB", Map.of('B', Items.BRICK)));
		ItemStack raw = craft(level, "BBB/B B/BBB", Map.of('B', Items.CLAY_BALL));
		check(raw.is(Home.RAW_POT), "an unfired pot can be crafted", raw);
		for (var fire : List.of(RecipeType.SMELTING, RecipeType.CAMPFIRE_COOKING)) {
			var in = new net.minecraft.world.item.crafting.SingleRecipeInput(raw);
			made.put(Home.STORAGE_POT, fired(level, fire, in));
			check(made.get(Home.STORAGE_POT).is(Home.STORAGE_POT.asItem()), fire + " makes it a storage pot", made.get(Home.STORAGE_POT));
		}
		for (Item coal : List.of(Items.COAL, Items.CHARCOAL)) {
			ItemStack paint = craft(level, "C/K/B", Map.of('C', coal, 'K', Items.CLAY_BALL, 'B', Items.BOWL));
			check(paint.is(CavePainting.PAINT), "cave paint can be crafted with " + coal, paint);
		}
		for (Block b : Home.ALL) {
			ItemStack out = made.getOrDefault(b, ItemStack.EMPTY);
			int want = b == Home.BRASS_LANTERN ? 4 : b == Home.CANDLE_SCONCE ? 2 : 1;
			check(out.is(b.asItem()) && out.getCount() == want, b + " can be crafted", out);
		}
		done(helper);
	}

	private static <T extends net.minecraft.world.item.crafting.Recipe<net.minecraft.world.item.crafting.SingleRecipeInput>> ItemStack fired(ServerLevel level, RecipeType<T> fire, net.minecraft.world.item.crafting.SingleRecipeInput in) {
		return level.recipeAccess().getRecipeFor(fire, in, level).map(r -> r.value().assemble(in, level.registryAccess())).orElse(ItemStack.EMPTY);
	}

	@GameTest
	public void storagePot(GameTestHelper helper) {
		ServerLevel level = helper.getLevel();
		BlockPos at = room(helper);
		Player player = helper.makeMockPlayer(GameType.SURVIVAL);
		player.setPos(Vec3.atCenterOf(at.north()));
		level.setBlockAndUpdate(at, Home.STORAGE_POT.defaultBlockState());
		StorageEntity pot = (StorageEntity) level.getBlockEntity(at);
		pot.setItem(26, new ItemStack(Items.APPLE, 7));
		pot.startOpen(player);
		check(pot.getContainerSize() == 27 && level.getBlockState(at).getValue(BlockStateProperties.OPEN), "a storage pot has 27 slots and loses its lid", level.getBlockState(at));
		pot.stopOpen(player);
		check(!level.getBlockState(at).getValue(BlockStateProperties.OPEN), "and gets it back", level.getBlockState(at));
		level.destroyBlock(at, true);
		check(fallen(level, at).equals(Map.of(Items.APPLE, 7, Home.STORAGE_POT.asItem(), 1)), "and drops what was in it", fallen(level, at));
		sweep(level, at);
		done(helper);
	}

	private static void paint(ServerLevel level, Player player, BlockPos on, Direction face) {
		ItemStack s = player.getMainHandItem();
		s.useOn(new UseOnContext(level, player, InteractionHand.MAIN_HAND, s, new BlockHitResult(Vec3.atCenterOf(on).relative(face, 0.5), face, on, false)));
	}

	@GameTest
	public void cavePaintings(GameTestHelper helper) {
		ServerLevel level = helper.getLevel();
		BlockPos at = room(helper).above();
		Player player = helper.makeMockPlayer(GameType.SURVIVAL);
		for (Direction f : Direction.Plane.HORIZONTAL) {
			level.setBlockAndUpdate(at, Blocks.STONE.defaultBlockState());
			player.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(CavePainting.PAINT));
			BlockPos p = at.relative(f);
			paint(level, player, at, f);
			java.util.Set<Integer> seen = new java.util.HashSet<>();
			for (int i = 0; i < 8 && level.getBlockState(p).is(CavePainting.BLOCK); i++) {
				seen.add(level.getBlockState(p).getValue(CavePainting.DESIGN));
				paint(level, player, p, f);
			}
			check(seen.size() == 8 && level.getBlockState(p).getValue(BlockStateProperties.HORIZONTAL_FACING) == f && player.getMainHandItem().getDamageValue() == 9, "eight paintings facing " + f, seen + " " + player.getMainHandItem().getDamageValue());
			level.setBlockAndUpdate(at, Blocks.AIR.defaultBlockState());
			check(level.getBlockState(p).isAir(), "it goes with its wall", level.getBlockState(p));
		}
		level.setBlockAndUpdate(at, Blocks.STONE.defaultBlockState());
		player.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(CavePainting.PAINT));
		paint(level, player, at, Direction.UP);
		check(level.getBlockState(at.above()).isAir() && player.getMainHandItem().getDamageValue() == 0, "not on a floor", level.getBlockState(at.above()));
		done(helper);
	}

	@GameTest
	public void allDropThemselves(GameTestHelper helper) {
		ServerLevel level = helper.getLevel();
		Player player = helper.makeMockPlayer(GameType.SURVIVAL);
		BlockPos at = room(helper);
		for (Block b : Home.ALL) {
			boolean hangs = b == Home.BRASS_CHANDELIER || b == Home.ANTLER_CHANDELIER, wall = b == Home.CANDLE_SCONCE;
			Direction to = hangs ? Direction.UP : wall ? Direction.SOUTH : Direction.DOWN;
			if (hangs || wall) level.setBlockAndUpdate(at.relative(to), Blocks.STONE.defaultBlockState());
			place(level, player, b, at.relative(to), to.getOpposite());
			boolean there = level.getBlockState(at).is(b);
			level.destroyBlock(at, true);
			check(there && fallen(level, at).equals(Map.of(b.asItem(), 1)), b + " can be placed and drops itself", there + " " + fallen(level, at));
			if (hangs || wall) level.setBlockAndUpdate(at.relative(to), Blocks.AIR.defaultBlockState());
			sweep(level, at);
		}
		done(helper);
	}

	@GameTest
	public void lightsNeedSomethingToHoldThem(GameTestHelper helper) {
		ServerLevel level = helper.getLevel();
		Player player = helper.makeMockPlayer(GameType.SURVIVAL);
		BlockPos at = room(helper).above();
		for (Block b : List.of(Home.BRASS_CHANDELIER, Home.ANTLER_CHANDELIER, Home.CANDLE_SCONCE, Home.GLASS_LAMP)) {
			Direction to = b == Home.GLASS_LAMP ? Direction.DOWN : b == Home.CANDLE_SCONCE ? Direction.SOUTH : Direction.UP, off = b == Home.CANDLE_SCONCE ? Direction.UP : Direction.SOUTH;
			level.setBlockAndUpdate(at.relative(off), Blocks.STONE.defaultBlockState());
			place(level, player, b, at.relative(off), off.getOpposite());
			check(level.getBlockState(at).isAir(), b + " does not float", level.getBlockState(at));
			level.setBlockAndUpdate(at.relative(off), Blocks.AIR.defaultBlockState());
			level.setBlockAndUpdate(at.relative(to), Blocks.STONE.defaultBlockState());
			place(level, player, b, at.relative(to), to.getOpposite());
			boolean there = level.getBlockState(at).is(b) && level.getBlockState(at).getLightEmission() >= 12;
			level.setBlockAndUpdate(at.relative(to), Blocks.AIR.defaultBlockState());
			check(there && level.getBlockState(at).isAir() && fallen(level, at).equals(Map.of(b.asItem(), 1)), b + " falls when its hold goes", there + " " + fallen(level, at));
			sweep(level, at);
		}
		done(helper);
	}

	@GameTest
	public void shelvesAndRacks(GameTestHelper helper) {
		ServerLevel level = helper.getLevel();
		Player player = helper.makeMockPlayer(GameType.SURVIVAL);
		BlockPos at = room(helper);
		Vec3 mid = Vec3.atCenterOf(at);
		for (Direction f : Direction.Plane.HORIZONTAL) {
			level.setBlockAndUpdate(at, Home.SHELF.defaultBlockState().setValue(BlockStateProperties.HORIZONTAL_FACING, f));
			// Seen from the front, right is the counterclockwise side.
			Direction right = f.getCounterClockWise();
			List<Item> things = List.of(Items.APPLE, Items.BREAD, Items.CARROT, Items.POTATO);
			for (int i = 0; i < 4; i++) {
				ItemStack s = new ItemStack(things.get(i), 5);
				s.set(DataComponents.CUSTOM_NAME, Component.literal("mine"));
				player.setItemInHand(InteractionHand.MAIN_HAND, s);
				click(level, player, at, mid.relative(right, i % 2 == 1 ? 0.3 : -0.3).add(0, i > 1 ? 0.3 : -0.3, 0));
			}
			DisplayEntity d = (DisplayEntity) level.getBlockEntity(at);
			boolean all = true;
			for (int i = 0; i < 4; i++) all &= d.items.get(i).is(things.get(i)) && d.items.get(i).getCount() == 5;
			check(all && player.getMainHandItem().isEmpty(), "a shelf facing " + f + " takes four things", d.items);
			player.getInventory().clearContent();
			click(level, player, at, mid.relative(right, 0.3).add(0, -0.3, 0));
			ItemStack back = player.getInventory().getItem(0);
			check(back.is(Items.BREAD) && back.getCount() == 5 && back.has(DataComponents.CUSTOM_NAME) && d.items.get(1).isEmpty(), "and gives them back as they were", back);
			player.getInventory().clearContent();
			level.destroyBlock(at, true);
			check(fallen(level, at).equals(Map.of(Items.APPLE, 5, Items.CARROT, 5, Items.POTATO, 5, Home.SHELF.asItem(), 1)), "the rest falls out", fallen(level, at));
			sweep(level, at);
		}
		level.setBlockAndUpdate(at, Home.TOOL_RACK.defaultBlockState());
		DisplayEntity rack = (DisplayEntity) level.getBlockEntity(at);
		player.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(Items.APPLE, 3));
		click(level, player, at, mid);
		check(player.getMainHandItem().getCount() == 3 && rack.items.stream().allMatch(ItemStack::isEmpty), "a tool rack takes no apples", player.getMainHandItem());
		player.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(Items.IRON_SWORD));
		click(level, player, at, mid);
		check(player.getMainHandItem().isEmpty() && rack.items.stream().anyMatch(s -> s.is(Items.IRON_SWORD)), "but a sword", rack.items);
		done(helper);
	}

	@GameTest
	public void crates(GameTestHelper helper) {
		ServerLevel level = helper.getLevel();
		Player player = helper.makeMockPlayer(GameType.SURVIVAL);
		BlockPos at = room(helper);
		Vec3 mid = Vec3.atCenterOf(at);
		level.setBlockAndUpdate(at, Home.CRATE.defaultBlockState());
		CrateEntity c = (CrateEntity) level.getBlockEntity(at);
		for (int i = 0; i < 33; i++) {
			player.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(Items.COBBLESTONE, 64));
			click(level, player, at, mid);
		}
		check(c.count == 2048 && player.getMainHandItem().getCount() == 64, "a crate holds 32 stacks and no more", c.count + " " + player.getMainHandItem());
		player.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(Items.DIRT, 5));
		click(level, player, at, mid);
		check(c.count == 2048 && player.getMainHandItem().getCount() == 5, "of one kind", player.getMainHandItem());
		player.getInventory().clearContent();
		click(level, player, at, mid);
		check(c.count == 1984 && player.getInventory().countItem(Items.COBBLESTONE) == 64, "an empty hand takes a stack", c.count);
		player.getInventory().clearContent();
		player.setShiftKeyDown(true);
		click(level, player, at, mid);
		player.setShiftKeyDown(false);
		check(c.count == 1983 && player.getInventory().countItem(Items.COBBLESTONE) == 1, "a sneaking one a single piece", c.count);
		level.destroyBlock(at, true);
		check(fallen(level, at).equals(Map.of(Items.COBBLESTONE, 1983, Home.CRATE.asItem(), 1)), "and it all falls out", fallen(level, at));
		sweep(level, at);
		done(helper);
	}

	@GameTest
	public void trunksBasketsAndVessels(GameTestHelper helper) {
		ServerLevel level = helper.getLevel();
		BlockPos at = room(helper);
		Map.of(Home.TRUNK, 54, Home.REED_BASKET, 9, Home.STORAGE_VESSEL, 27).forEach((b, size) -> {
			level.setBlockAndUpdate(at, b.defaultBlockState());
			KeepEntity k = (KeepEntity) level.getBlockEntity(at);
			k.setItem(size - 1, new ItemStack(Items.APPLE, 7));
			var saved = k.saveWithoutMetadata(level.registryAccess());
			KeepEntity again = (KeepEntity) net.minecraft.world.level.block.entity.BlockEntity.loadStatic(at, b.defaultBlockState(), k.saveWithFullMetadata(level.registryAccess()), level.registryAccess());
			Player player = helper.makeMockPlayer(GameType.SURVIVAL);
			var menu = k.createMenu(1, player.getInventory(), player);
			check(k.getContainerSize() == size && again.getItem(size - 1).getCount() == 7 && menu.slots.size() == size + 36, b + " has " + size + " slots, opens and is remembered", saved);
			level.destroyBlock(at, true);
			check(fallen(level, at).equals(Map.of(Items.APPLE, 7, b.asItem(), 1)), "and drops what was in it", fallen(level, at));
			sweep(level, at);
		});
		done(helper);
	}
}

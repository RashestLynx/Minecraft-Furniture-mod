package dev.livingfurniture.test;

import dev.livingfurniture.LivingFurniture;
import dev.livingfurniture.block.SeatEntity;
import dev.livingfurniture.block.StorageEntity;
import dev.livingfurniture.decor.PieceBlock;
import dev.livingfurniture.decor.Pieces;
import dev.livingfurniture.decor.Spec;
import net.fabricmc.fabric.api.gametest.v1.GameTest;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.item.crafting.ShapedRecipe;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/** All decorations of tools/pieces.py. */
public class PiecesTest {
	private static final int QUIET = Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE | Block.UPDATE_SUPPRESS_DROPS;

	private static Block block(String name) {
		Block b = BuiltInRegistries.BLOCK.getValue(LivingFurniture.id(name));
		if (b == Blocks.AIR) throw new IllegalArgumentException("no block " + name);
		return b;
	}

	private static void check(GameTestHelper helper, boolean ok, String claim, Object seen) {
		if (!ok) throw helper.assertionException(Component.literal("FAILED: " + claim + ", but: " + seen));
	}

	/** An empty room, 9 wide and 5 high, high above the other tests. */
	private static BlockPos room(GameTestHelper helper, int up) {
		BlockPos mid = helper.absolutePos(new BlockPos(3, 2, 3)).above(up);
		clear(helper.getLevel(), mid);
		return mid;
	}

	private static void clear(ServerLevel level, BlockPos mid) {
		for (BlockPos p : BlockPos.betweenClosed(mid.offset(-4, -1, -4), mid.offset(4, 4, 4))) {
			BlockState s = (p.getY() < mid.getY() ? Blocks.STONE : Blocks.AIR).defaultBlockState();
			if (level.getBlockState(p) != s) level.setBlock(p, s, QUIET);
		}
		level.getEntitiesOfClass(Entity.class, new AABB(mid).inflate(5), e -> !(e instanceof Player)).forEach(Entity::discard);
	}

	/** Puts it down as somebody would who looks that way: on the floor, at a wall or under a ceiling. */
	private static BlockState put(ServerLevel level, Player player, Block b, BlockPos at, Direction looks) {
		String mount = ((PieceBlock) b).spec.mount;
		Direction face = "wall".equals(mount) ? looks.getOpposite() : "ceiling".equals(mount) ? Direction.DOWN : Direction.UP;
		BlockPos on = at.relative(face.getOpposite());
		if (level.getBlockState(on).isAir()) level.setBlock(on, Blocks.STONE.defaultBlockState(), QUIET);
		player.setYRot(looks.toYRot());
		ItemStack one = new ItemStack(b);
		player.setItemInHand(InteractionHand.MAIN_HAND, one);
		((BlockItem) one.getItem()).place(new BlockPlaceContext(player, InteractionHand.MAIN_HAND, one, new BlockHitResult(Vec3.atCenterOf(on).relative(face, 0.5), face, on, false)));
		player.setItemInHand(InteractionHand.MAIN_HAND, ItemStack.EMPTY);
		return level.getBlockState(at);
	}

	private static BlockState put(ServerLevel level, Player player, String name, BlockPos at) {
		return put(level, player, block(name), at, Direction.SOUTH);
	}

	private static void click(ServerLevel level, Player player, BlockPos at) {
		level.getBlockState(at).useWithoutItem(level, player, new BlockHitResult(Vec3.atCenterOf(at), Direction.UP, at, false));
	}

	private static List<BlockPos> where(ServerLevel level, Block b, BlockPos mid) {
		List<BlockPos> all = new ArrayList<>();
		for (BlockPos p : BlockPos.betweenClosed(mid.offset(-4, 0, -4), mid.offset(4, 4, 4))) if (level.getBlockState(p).is(b)) all.add(p.immutable());
		return all;
	}

	private static int dropped(ServerLevel level, BlockPos mid, Block b) {
		int n = 0;
		for (ItemEntity e : level.getEntitiesOfClass(ItemEntity.class, new AABB(mid).inflate(5))) if (e.getItem().is(b.asItem())) n += e.getItem().getCount();
		return n;
	}

	@GameTest
	public void recipes(GameTestHelper helper) {
		ServerLevel level = helper.getLevel();
		List<String> bad = new ArrayList<>();
		for (Block b : Pieces.ALL) {
			var id = BuiltInRegistries.BLOCK.getKey(b);
			var r = level.getServer().getRecipeManager().byKey(ResourceKey.create(Registries.RECIPE, id));
			if (r.isEmpty() || !(r.get().value() instanceof ShapedRecipe s) || !s.assemble(null, level.registryAccess()).is(b.asItem())) bad.add(id.getPath());
		}
		check(helper, bad.isEmpty(), "every decoration can be crafted", bad);
		check(helper, Pieces.ALL.size() == 568, "there are 568", Pieces.ALL.size());
		helper.succeed();
	}

	/** Every one goes down whole and comes up as one item, whichever of its blocks is broken. */
	@GameTest
	public void allOfThem(GameTestHelper helper) {
		ServerLevel level = helper.getLevel();
		Player player = helper.makeMockPlayer(GameType.SURVIVAL);
		BlockPos mid = room(helper, 20);
		List<String> bad = new ArrayList<>();
		Set<String> kinds = new HashSet<>();
		for (Block b : Pieces.ALL) {
			Spec s = ((PieceBlock) b).spec;
			int size = s.cells == null ? 1 : s.cells.length;
			// The first of each kind in all four directions and by each of its blocks.
			boolean first = kinds.add(s.kind);
			for (int way = 0; way < (first ? 4 : 1); way++) for (int by = first ? 0 : size - 1; by < (first && way == 0 ? size : first ? 1 : size); by++) {
				put(level, player, b, mid, Direction.from2DDataValue(way));
				List<BlockPos> all = where(level, b, mid);
				if (all.size() != size) bad.add(s.id + " has " + all.size() + " blocks facing " + way);
				else {
					level.destroyBlock(all.get(by), true, player);
					int left = where(level, b, mid).size(), n = dropped(level, mid, b);
					if (left != 0 || n != 1) bad.add(s.id + " leaves " + left + " blocks and drops " + n + " by block " + by);
				}
				clear(level, mid);
			}
		}
		check(helper, bad.isEmpty(), "all can be placed and drop themselves", bad.size() + " " + bad.subList(0, Math.min(12, bad.size())));
		helper.succeed();
	}

	/** What a click does, for one of every kind: it opens, lights up or changes, everywhere at once, and back again. */
	@GameTest
	public void clicks(GameTestHelper helper) {
		ServerLevel level = helper.getLevel();
		Player player = helper.makeMockPlayer(GameType.SURVIVAL);
		BlockPos mid = room(helper, 30);
		Set<String> kinds = new HashSet<>();
		List<String> bad = new ArrayList<>();
		for (Block b : Pieces.ALL) {
			Spec s = ((PieceBlock) b).spec;
			if (!kinds.add(s.kind) || s.sits != null || s.store || s.clock || s.toggle == null && s.pick == 0) continue;
			put(level, player, b, mid, Direction.SOUTH);
			List<BlockPos> all = where(level, b, mid);
			BlockState was = level.getBlockState(all.getLast());
			int n = s.toggle != null ? 2 : s.pick;
			for (int i = 0; i < n; i++) {
				click(level, player, all.getFirst());
				BlockState is = level.getBlockState(all.getLast());
				if (is.equals(was) != (i == n - 1)) bad.add(s.id + " after click " + (i + 1) + ": " + is);
				if (s.toggle != null && s.light > 0 && (is.getLightEmission() > 0) != is.getValue(s.toggle.equals("lit") ? BlockStateProperties.LIT : BlockStateProperties.OPEN)) bad.add(s.id + " shines wrongly");
			}
			clear(level, mid);
		}
		check(helper, bad.isEmpty(), "clicks work", bad);
		helper.succeed();
	}

	@GameTest
	public void curtainsJoinAndOpen(GameTestHelper helper) {
		ServerLevel level = helper.getLevel();
		Player player = helper.makeMockPlayer(GameType.SURVIVAL);
		BlockPos mid = room(helper, 40), up = mid.above(), side = up.east(), low = mid.east();
		put(level, player, "red_curtain", up);
		put(level, player, "blue_curtain", side);
		for (BlockPos p : new BlockPos[]{mid, low}) level.setBlock(p, Block.updateFromNeighbourShapes(level.getBlockState(up), level, p), Block.UPDATE_ALL);
		BlockState a = level.getBlockState(mid), b = level.getBlockState(side);
		check(helper, a.getValue(PieceBlock.UP) && !level.getBlockState(up).getValue(PieceBlock.UP), "only the upper row has a rod", a);
		check(helper, a.getValue(PieceBlock.LEFT) != a.getValue(PieceBlock.RIGHT) && b.getValue(PieceBlock.LEFT) != b.getValue(PieceBlock.RIGHT) && a.getValue(PieceBlock.LEFT) == b.getValue(PieceBlock.RIGHT), "neighbours join", a + " " + b);
		check(helper, a.getValue(PieceBlock.RIGHT), "facing north, east is to the right", a);
		click(level, player, low);
		for (BlockPos p : new BlockPos[]{mid, up, side, low}) check(helper, level.getBlockState(p).getValue(BlockStateProperties.OPEN), "one click opens them all", p);
		helper.succeed();
	}

	@GameTest
	public void wallPiecesFall(GameTestHelper helper) {
		ServerLevel level = helper.getLevel();
		Player player = helper.makeMockPlayer(GameType.SURVIVAL);
		BlockPos mid = room(helper, 50);
		for (String n : new String[]{"oak_mirror", "oak_ceiling_fan", "red_rug"}) {
			Block b = block(n);
			put(level, player, b, mid, Direction.SOUTH);
			String m = ((PieceBlock) b).spec.mount;
			BlockPos holds = m.equals("wall") ? mid.south() : m.equals("ceiling") ? mid.above() : mid.below();
			level.setBlockAndUpdate(holds, Blocks.AIR.defaultBlockState());
			check(helper, level.getBlockState(mid).isAir() && dropped(level, mid, b) == 1, n + " falls with what holds it", level.getBlockState(mid) + " " + dropped(level, mid, b));
			clear(level, mid);
		}
		helper.succeed();
	}

	@GameTest
	public void dyes(GameTestHelper helper) {
		ServerLevel level = helper.getLevel();
		Player player = helper.makeMockPlayer(GameType.SURVIVAL);
		BlockPos mid = room(helper, 60);
		Set<String> kinds = new HashSet<>();
		for (Block b : Pieces.ALL) {
			Spec s = ((PieceBlock) b).spec;
			if (!s.dye || !kinds.add(s.kind)) continue;
			put(level, player, b, mid, Direction.SOUTH);
			List<BlockPos> all = where(level, b, mid);
			ItemStack dye = new ItemStack(Items.LIME_DYE, 2);
			player.setItemInHand(InteractionHand.MAIN_HAND, dye);
			level.getBlockState(all.getLast()).useItemOn(dye, level, player, InteractionHand.MAIN_HAND, new BlockHitResult(Vec3.atCenterOf(all.getLast()), Direction.UP, all.getLast(), false));
			check(helper, where(level, block("lime_" + s.kind), mid).equals(all) && dye.getCount() == 1, "a dye colors all of a " + s.kind, where(level, block("lime_" + s.kind), mid) + " " + dye);
			clear(level, mid);
		}
		check(helper, kinds.size() == 14, "14 kinds can be dyed", kinds);
		helper.succeed();
	}

	@GameTest
	public void seats(GameTestHelper helper) {
		ServerLevel level = helper.getLevel();
		Player player = helper.makeMockPlayer(GameType.SURVIVAL);
		BlockPos mid = room(helper, 70);
		Set<String> kinds = new HashSet<>();
		for (Block b : Pieces.ALL) {
			Spec s = ((PieceBlock) b).spec;
			if (s.sits == null || !kinds.add(s.kind)) continue;
			put(level, player, b, mid, Direction.SOUTH);
			int seats = 0, want = 0;
			for (double[] d : s.sits) if (d != null) want++;
			for (BlockPos p : where(level, b, mid)) {
				Player guest = helper.makeMockPlayer(GameType.SURVIVAL);
				click(level, guest, p);
				if (guest.getVehicle() instanceof SeatEntity seat) {
					seats++;
					// At a table people look at the table.
					if (s.kind.equals("picnic_table")) check(helper, (seat.getZ() < mid.getZ() + 1.5) == (Math.abs(seat.getYRot()) < 1), "they look at the table", seat.position() + " " + seat.getYRot());
				}
			}
			check(helper, seats == want, "a " + s.kind + " has room for " + want, seats);
			clear(level, mid);
		}
		check(helper, kinds.size() == 9, "9 kinds to sit on", kinds);
		helper.succeed();
	}

	@GameTest
	public void storage(GameTestHelper helper) {
		ServerLevel level = helper.getLevel();
		Player player = helper.makeMockPlayer(GameType.SURVIVAL);
		BlockPos mid = room(helper, 80);
		Set<String> kinds = new HashSet<>();
		for (Block b : Pieces.ALL) {
			Spec s = ((PieceBlock) b).spec;
			if (!s.store || !kinds.add(s.kind)) continue;
			put(level, player, b, mid, Direction.SOUTH);
			check(helper, level.getBlockEntity(mid) instanceof StorageEntity, s.kind + " holds things", level.getBlockEntity(mid));
			StorageEntity box = (StorageEntity) level.getBlockEntity(mid);
			box.setItem(5, new ItemStack(Items.DIAMOND, 7));
			box.startOpen(player);
			List<BlockPos> all = where(level, b, mid);
			if (s.toggle != null) for (BlockPos p : all) check(helper, level.getBlockState(p).getValue(BlockStateProperties.OPEN), s.kind + " opens", level.getBlockState(p));
			box.stopOpen(player);
			if (s.toggle != null) for (BlockPos p : all) check(helper, !level.getBlockState(p).getValue(BlockStateProperties.OPEN), s.kind + " shuts", level.getBlockState(p));
			check(helper, level.getBlockEntity(mid) == box && box.getItem(5).getCount() == 7, s.kind + " keeps them", box.getItem(5));
			level.destroyBlock(all.getLast(), true, player);
			int gems = level.getEntitiesOfClass(ItemEntity.class, new AABB(mid).inflate(5), e -> e.getItem().is(Items.DIAMOND)).stream().mapToInt(e -> e.getItem().getCount()).sum();
			check(helper, gems == 7 && dropped(level, mid, b) == 1, s.kind + " spills them", gems + " " + dropped(level, mid, b));
			clear(level, mid);
		}
		check(helper, kinds.size() == 6, "6 kinds with room inside", kinds);
		helper.succeed();
	}

	@GameTest
	public void clocksAndVending(GameTestHelper helper) {
		ServerLevel level = helper.getLevel();
		Player player = helper.makeMockPlayer(GameType.SURVIVAL);
		BlockPos mid = room(helper, 90);
		BlockState c = put(level, player, "oak_wall_clock", mid);
		int hour = (int) ((level.getDayTime() + 6000) / 1000 % 12);
		check(helper, c.toString().contains("pick=" + hour), "the clock is right", c + " at " + hour);
		clear(level, mid);
		put(level, player, "red_vending_machine", mid);
		click(level, player, mid.above());
		check(helper, level.getEntitiesOfClass(ItemEntity.class, new AABB(mid).inflate(3)).isEmpty(), "nothing is free", "");
		player.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(Items.EMERALD, 3));
		click(level, player, mid.above());
		check(helper, level.getEntitiesOfClass(ItemEntity.class, new AABB(mid).inflate(3)).size() == 1 && player.getMainHandItem().getCount() == 2, "one snack for one emerald", player.getMainHandItem());
		player.setItemInHand(InteractionHand.MAIN_HAND, ItemStack.EMPTY);
		clear(level, mid);
		for (String n : new String[]{"piano", "record_player", "dartboard"}) {
			put(level, player, n, mid);
			click(level, player, mid);
			clear(level, mid);
		}
		helper.succeed();
	}

	/** Five stations and off; the bulb hangs from the ceiling and goes out. */
	@GameTest
	public void radioAndBulb(GameTestHelper helper) {
		ServerLevel level = helper.getLevel();
		Player player = helper.makeMockPlayer(GameType.SURVIVAL);
		BlockPos mid = room(helper, 110);
		put(level, player, "radio", mid);
		for (int n = 1; n <= 6; n++) {
			check(helper, level.getBlockState(mid).toString().contains("pick=" + (n - 1)), "station " + (n - 1), level.getBlockState(mid));
			click(level, player, mid);
		}
		check(helper, level.getBlockState(mid).toString().contains("pick=0"), "off again", level.getBlockState(mid));
		clear(level, mid);
		level.setBlock(mid.above(), net.minecraft.world.level.block.Blocks.STONE.defaultBlockState(), 3);
		put(level, player, "light_bulb", mid);
		check(helper, level.getBlockState(mid).getLightEmission() == 15, "the bulb shines", level.getBlockState(mid));
		click(level, player, mid);
		check(helper, level.getBlockState(mid).getLightEmission() == 0, "and goes out", level.getBlockState(mid));
		level.setBlock(mid.above(), net.minecraft.world.level.block.Blocks.AIR.defaultBlockState(), 3);
		check(helper, level.getBlockState(mid).isAir(), "it falls with its ceiling", level.getBlockState(mid));
		clear(level, mid);
		helper.succeed();
	}

	/** Breaking the far end in creative leaves nothing behind. */
	@GameTest
	public void creative(GameTestHelper helper) {
		ServerLevel level = helper.getLevel();
		Player player = helper.makeMockPlayer(GameType.CREATIVE);
		BlockPos mid = room(helper, 100);
		for (String n : new String[]{"oak_wardrobe", "fountain", "red_framed_bed"}) {
			Block b = block(n);
			put(level, player, b, mid, Direction.SOUTH);
			BlockPos last = where(level, b, mid).getLast();
			b.playerWillDestroy(level, last, level.getBlockState(last), player);
			level.removeBlock(last, false);
			check(helper, where(level, b, mid).isEmpty() && dropped(level, mid, b) == 0, n + " is gone", where(level, b, mid) + " " + dropped(level, mid, b));
			clear(level, mid);
		}
		helper.succeed();
	}
}

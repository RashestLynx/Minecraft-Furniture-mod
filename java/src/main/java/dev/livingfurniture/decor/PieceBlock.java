package dev.livingfurniture.decor;

import com.mojang.serialization.MapCodec;
import dev.livingfurniture.LivingFurniture;
import dev.livingfurniture.block.SeatBlock;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.DyeItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.ScheduledTickAccess;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.PipeBlock;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.HashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

/** Any decoration. Its Spec says how many blocks it has, what a click does and which others it joins. */
public class PieceBlock extends SeatBlock {
	public static final BooleanProperty LEFT = BooleanProperty.create("left"), RIGHT = BooleanProperty.create("right"), UP = BlockStateProperties.UP;
	private static final Map<Integer, IntegerProperty> PARTS = new HashMap<>(), PICKS = new HashMap<>();
	/** How often a clock looks at the sun. */
	private static final int LOOK = 100;
	/** The game asks a block for its states before the block knows what it is. */
	private static Spec making;
	public final Spec spec;

	static PieceBlock make(Properties p, Spec s) {
		making = s;
		return s.store ? new StorePieceBlock(p, s) : new PieceBlock(p, s);
	}

	PieceBlock(Properties props, Spec s) {
		super(props, 0);
		spec = s;
		BlockState d = defaultBlockState();
		if (s.face) d = d.setValue(FACING, Direction.NORTH);
		if (s.cells != null) d = d.setValue(part(s), 0);
		if (s.toggle != null) d = d.setValue(toggle(s), s.on);
		if (s.pick > 0) d = d.setValue(pick(s), s.first);
		for (BooleanProperty b : joins(s)) d = d.setValue(b, false);
		registerDefaultState(d);
	}

	static BooleanProperty toggle(Spec s) {
		return s.toggle.equals("lit") ? BlockStateProperties.LIT : BlockStateProperties.OPEN;
	}

	static IntegerProperty part(Spec s) {
		return PARTS.computeIfAbsent(s.size(), n -> IntegerProperty.create("part", 0, n - 1));
	}

	static IntegerProperty pick(Spec s) {
		return PICKS.computeIfAbsent(s.pick, n -> IntegerProperty.create("pick", 0, n - 1));
	}

	private static List<BooleanProperty> joins(Spec s) {
		return switch (s.joins == null ? "" : s.joins) {
			case "row" -> List.of(LEFT, RIGHT);
			case "sheet" -> List.of(LEFT, RIGHT, UP);
			case "flat" -> List.of(PipeBlock.NORTH, PipeBlock.EAST, PipeBlock.SOUTH, PipeBlock.WEST);
			default -> List.of();
		};
	}

	@Override
	protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) {
		Spec s = making;
		if (s.face) b.add(FACING);
		if (s.cells != null) b.add(part(s));
		if (s.toggle != null) b.add(toggle(s));
		if (s.pick > 0) b.add(pick(s));
		joins(s).forEach(b::add);
	}

	@Override
	protected MapCodec<? extends HorizontalDirectionalBlock> codec() {
		return simpleCodec(p -> make(p, spec));
	}

	private Direction facing(BlockState s) {
		return spec.face ? s.getValue(FACING) : Direction.NORTH;
	}

	int partOf(BlockState s) {
		return spec.cells == null ? 0 : s.getValue(part(spec));
	}

	BlockPos first(BlockState s, BlockPos pos) {
		return pos.subtract(spec.offset(partOf(s), facing(s)));
	}

	/** All blocks of this piece that are really there. */
	List<BlockPos> whole(BlockState s, Level level, BlockPos pos) {
		List<BlockPos> all = new ArrayList<>();
		for (int i = 0; i < spec.size(); i++) {
			BlockPos p = first(s, pos).offset(spec.offset(i, facing(s)));
			BlockState o = level.getBlockState(p);
			if (o.is(s.getBlock()) && partOf(o) == i && facing(o) == facing(s)) all.add(p);
		}
		return all;
	}

	@Override
	protected VoxelShape getShape(BlockState s, BlockGetter level, BlockPos pos, CollisionContext c) {
		return spec.shape(partOf(s), facing(s));
	}

	// ---------------------------------------------------------------- where it stands

	@Override
	public BlockState getStateForPlacement(BlockPlaceContext c) {
		BlockState s = defaultBlockState();
		Direction f = c.getHorizontalDirection().getOpposite();
		if ("wall".equals(spec.mount) && c.getClickedFace().getAxis().isHorizontal()) f = c.getClickedFace();
		if (spec.face) s = s.setValue(FACING, f);
		for (int i = 1; i < spec.size(); i++) {
			BlockPos p = c.getClickedPos().offset(spec.offset(i, f));
			if (p.getY() > c.getLevel().getMaxY() || !c.getLevel().getBlockState(p).canBeReplaced(c) || !c.getLevel().getWorldBorder().isWithinBounds(p)) return null;
		}
		if (spec.clock) s = s.setValue(pick(spec), hour(c.getLevel()));
		return joined(s, c.getLevel(), c.getClickedPos());
	}

	@Override
	public void setPlacedBy(Level level, BlockPos pos, BlockState s, LivingEntity by, ItemStack stack) {
		for (int i = 1; i < spec.size(); i++) level.setBlock(pos.offset(spec.offset(i, facing(s))), s.setValue(part(spec), i), UPDATE_ALL);
	}

	@Override
	protected boolean canSurvive(BlockState s, LevelReader level, BlockPos pos) {
		if (spec.mount == null || partOf(s) != 0) return true;
		return switch (spec.mount) {
			case "wall" -> level.getBlockState(pos.relative(facing(s).getOpposite())).isFaceSturdy(level, pos.relative(facing(s).getOpposite()), facing(s), net.minecraft.world.level.block.SupportType.CENTER);
			case "ceiling" -> canSupportCenter(level, pos.above(), Direction.DOWN);
			default -> !level.isEmptyBlock(pos.below());
		};
	}

	@Override
	protected BlockState updateShape(BlockState s, LevelReader level, ScheduledTickAccess ticks, BlockPos pos, Direction side, BlockPos next, BlockState other, RandomSource random) {
		if (!canSurvive(s, level, pos)) return Blocks.AIR.defaultBlockState();
		if (spec.cells != null) {
			BlockPos first = pos.subtract(spec.offset(partOf(s), facing(s)));
			for (int i = 0; i < spec.size(); i++)
				if (first.offset(spec.offset(i, facing(s))).equals(next) && !(other.is(this) && partOf(other) == i && facing(other) == facing(s))) return Blocks.AIR.defaultBlockState();
		}
		return joined(s, level, pos);
	}

	/** In creative mode, breaking one block of it must not leave the first one behind as an item. */
	@Override
	public BlockState playerWillDestroy(Level level, BlockPos pos, BlockState s, Player player) {
		if (!level.isClientSide() && player.isCreative() && partOf(s) != 0) {
			BlockPos first = pos.subtract(spec.offset(partOf(s), facing(s)));
			if (level.getBlockState(first).is(this)) level.setBlock(first, Blocks.AIR.defaultBlockState(), UPDATE_ALL | UPDATE_SUPPRESS_DROPS);
		}
		return super.playerWillDestroy(level, pos, s, player);
	}

	/** Whether this one goes on over there: the same kind, in any color or wood, facing the same way. */
	private boolean goesOn(BlockState s, LevelReader level, BlockPos to) {
		BlockState o = level.getBlockState(to);
		return o.getBlock() instanceof PieceBlock p && p.spec.kind.equals(spec.kind) && p.facing(o) == facing(s) && p.partOf(o) == partOf(s);
	}

	private BlockState joined(BlockState s, LevelReader level, BlockPos pos) {
		if (spec.joins == null) return s;
		if (spec.joins.equals("flat")) {
			for (Direction d : Direction.Plane.HORIZONTAL) s = s.setValue(PipeBlock.PROPERTY_BY_DIRECTION.get(d), level.getBlockState(pos.relative(d)).is(this));
			return s;
		}
		s = s.setValue(LEFT, goesOn(s, level, pos.relative(facing(s).getCounterClockWise()))).setValue(RIGHT, goesOn(s, level, pos.relative(facing(s).getClockWise())));
		return spec.joins.equals("sheet") ? s.setValue(UP, goesOn(s, level, pos.above())) : s;
	}

	/** All blocks that open or light up together with this one. */
	private Set<BlockPos> together(BlockState s, Level level, BlockPos pos) {
		Set<BlockPos> all = new LinkedHashSet<>();
		Deque<BlockPos> next = new ArrayDeque<>(List.of(pos));
		while (!next.isEmpty() && all.size() < 256) {
			BlockPos p = next.poll();
			BlockState o = level.getBlockState(p);
			if (!(o.getBlock() instanceof PieceBlock b) || !b.spec.kind.equals(spec.kind) || facing(o) != facing(s) || !all.add(p)) continue;
			BlockPos first = p.subtract(b.spec.offset(partOf(o), facing(o)));
			for (int i = 0; i < spec.size(); i++) next.add(first.offset(spec.offset(i, facing(o))));
			if (spec.joins == null || spec.joins.equals("flat")) continue;
			next.add(p.relative(facing(s).getClockWise()));
			next.add(p.relative(facing(s).getCounterClockWise()));
			if (!spec.joins.equals("sheet")) continue;
			next.add(p.above());
			next.add(p.below());
		}
		return all;
	}

	// ---------------------------------------------------------------- clicks

	@Override
	protected InteractionResult useItemOn(ItemStack stack, BlockState s, Level level, BlockPos pos, Player player, InteractionHand hand, BlockHitResult hit) {
		if (!spec.dye || !(stack.getItem() instanceof DyeItem dye)) return super.useItemOn(stack, s, level, pos, player, hand, hit);
		Block to = BuiltInRegistries.BLOCK.getValue(LivingFurniture.id(dye.getDyeColor().getName() + "_" + spec.kind));
		if (s.is(to)) return InteractionResult.CONSUME;
		if (!level.isClientSide()) {
			// All at once, or its blocks would take each other for strangers.
			for (BlockPos p : whole(s, level, pos)) level.setBlock(p, to.withPropertiesOf(level.getBlockState(p)), UPDATE_CLIENTS | UPDATE_KNOWN_SHAPE);
			if (spec.joins != null) {
				level.setBlock(pos, ((PieceBlock) to).joined(level.getBlockState(pos), level, pos), UPDATE_CLIENTS | UPDATE_KNOWN_SHAPE);
				level.getBlockState(pos).updateNeighbourShapes(level, pos, UPDATE_CLIENTS);
			}
			level.playSound(null, pos, SoundEvents.DYE_USE, SoundSource.BLOCKS, 1, 1);
			stack.consume(1, player);
		}
		return InteractionResult.SUCCESS;
	}

	@Override
	protected InteractionResult useWithoutItem(BlockState s, Level level, BlockPos pos, Player player, BlockHitResult hit) {
		if (spec.sits != null) {
			InteractionResult sat = sit(s, level, pos, player);
			if (sat != InteractionResult.PASS || spec.toggle == null || !player.isSecondaryUseActive()) return sat;
		}
		if (spec.sleep != null && spec.sleep[partOf(s)] >= 0) {
			if (player instanceof ServerPlayer p) Beds.sleep(p, first(s, pos).offset(spec.offset(spec.sleep[partOf(s)], facing(s))), s);
			return InteractionResult.SUCCESS;
		}
		if (spec.play != null && !spec.play.equals("record") && !spec.play.equals("radio")) {
			if (!level.isClientSide()) switch (spec.play) {
				case "piano" -> Plays.piano(level, pos, along(s, pos, hit));
				case "dart" -> Plays.dart(level, pos, player);
				default -> Plays.vend(level, first(s, pos), facing(s), player);
			}
			return InteractionResult.SUCCESS;
		}
		if (spec.clock) {
			if (!level.isClientSide()) player.displayClientMessage(Component.literal(time(level)), true);
			return InteractionResult.SUCCESS;
		}
		if (spec.toggle == null && spec.pick == 0) return InteractionResult.PASS;
		if (level.isClientSide()) return InteractionResult.SUCCESS;
		if (spec.toggle != null) {
			boolean on = !s.getValue(toggle(spec));
			for (BlockPos p : together(s, level, pos)) level.setBlock(p, level.getBlockState(p).setValue(toggle(spec), on), UPDATE_CLIENTS);
			if (spec.play != null) Plays.record(level, pos, on);
			sound(level, pos, spec.click == null ? "minecraft:block.lever.click" : spec.click, 0.5F, on ? 1.1F : 0.9F);
		} else {
			int n = (s.getValue(pick(spec)) + 1) % spec.pick;
			for (BlockPos p : together(s, level, pos)) level.setBlock(p, level.getBlockState(p).setValue(pick(spec), n), UPDATE_CLIENTS);
			if (spec.play != null) Plays.radio(level, pos, n, player);
			sound(level, pos, spec.click, 0.6F, 1);
		}
		return InteractionResult.SUCCESS;
	}

	/** Where along the piece somebody touched it, in blocks from its low end. */
	private double along(BlockState s, BlockPos pos, BlockHitResult hit) {
		BlockPos p = first(s, pos);
		double x = hit.getLocation().x - p.getX(), z = hit.getLocation().z - p.getZ();
		return switch (facing(s)) {
			case EAST -> z;
			case SOUTH -> 1 - x;
			case WEST -> 1 - z;
			default -> x;
		};
	}

	private InteractionResult sit(BlockState s, Level level, BlockPos pos, Player player) {
		int part = partOf(s);
		// Above a seat there may be more of it.
		for (int i = 0; spec.sits[part] == null && i < spec.size(); i++)
			if (spec.sits[i] != null && spec.cells[i][0] == spec.cells[part][0] && spec.cells[i][2] == spec.cells[part][2]) part = i;
		if (spec.sits[part] == null) return InteractionResult.PASS;
		Direction f = facing(s);
		for (int i = 0; i < spec.sits[part][1]; i++) f = f.getClockWise();
		return sitDown(level, first(s, pos).offset(spec.offset(part, facing(s))), player, spec.sits[part][0] / 16, f);
	}

	/** Music stops with what plays it. */
	@Override
	protected void affectNeighborsAfterRemoval(BlockState s, ServerLevel level, BlockPos pos, boolean moved) {
		if ("record".equals(spec.play) || "radio".equals(spec.play)) Plays.record(level, pos, false);
	}

	private static void sound(Level level, BlockPos pos, String id, float volume, float pitch) {
		if (id != null && !level.isClientSide()) level.playSound(null, pos, SoundEvent.createVariableRangeEvent(Identifier.parse(id)), SoundSource.BLOCKS, volume, pitch);
	}

	// ---------------------------------------------------------------- clocks

	/** The day begins at six in the morning. */
	private static int hour(Level level) {
		return (int) ((level.getDayTime() + 6000) / 1000 % 12);
	}

	private static String time(Level level) {
		long t = (level.getDayTime() + 6000) % 24000, h = t / 1000, m = t % 1000 * 60 / 1000;
		return "%d:%02d %s".formatted(h % 12 == 0 ? 12 : h % 12, m, h < 12 ? "AM" : "PM");
	}

	@Override
	protected void onPlace(BlockState s, Level level, BlockPos pos, BlockState old, boolean moved) {
		if (spec.clock && !old.is(this)) level.scheduleTick(pos, this, LOOK);
	}

	@Override
	protected void tick(BlockState s, ServerLevel level, BlockPos pos, RandomSource random) {
		if (!spec.clock) return;
		if (s.getValue(pick(spec)) != hour(level)) level.setBlock(pos, s.setValue(pick(spec), hour(level)), UPDATE_CLIENTS);
		level.scheduleTick(pos, this, LOOK);
	}

	@Override
	protected BlockState rotate(BlockState s, Rotation r) {
		return spec.face ? super.rotate(s, r) : s;
	}

	@Override
	protected BlockState mirror(BlockState s, Mirror m) {
		return spec.face && spec.cells == null ? super.mirror(s, m) : s;
	}
}

package dev.livingfurniture.home;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.ScheduledTickAccess;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/** A light with a flame of its own, which always burns. It falls when what it hangs from or stands on goes. */
public class FixtureBlock extends Block {
	public enum Hold { CEILING, WALL, FLOOR }

	public static final EnumProperty<Direction> FACING = BlockStateProperties.HORIZONTAL_FACING;
	private static final VoxelShape HANGING = box(1, 2, 1, 15, 16, 15), SMALL = box(4, 0, 4, 12, 12, 12);
	private final Hold hold;

	public FixtureBlock(Properties props, Hold hold) {
		super(props);
		this.hold = hold;
		registerDefaultState(defaultBlockState().setValue(FACING, Direction.NORTH));
	}

	@Override
	protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
		builder.add(FACING);
	}

	private Direction support(BlockState s) {
		return switch (hold) {
			case CEILING -> Direction.UP;
			case WALL -> s.getValue(FACING).getOpposite();
			case FLOOR -> Direction.DOWN;
		};
	}

	@Override
	public BlockState getStateForPlacement(BlockPlaceContext c) {
		Direction face = c.getClickedFace();
		BlockState s = defaultBlockState().setValue(FACING, face.getAxis().isHorizontal() ? face : c.getHorizontalDirection().getOpposite());
		return s.canSurvive(c.getLevel(), c.getClickedPos()) ? s : null;
	}

	@Override
	protected boolean canSurvive(BlockState s, LevelReader level, BlockPos pos) {
		Direction d = support(s);
		return Block.canSupportCenter(level, pos.relative(d), d.getOpposite());
	}

	@Override
	protected BlockState updateShape(BlockState s, LevelReader level, ScheduledTickAccess ticks, BlockPos pos, Direction d, BlockPos next, BlockState beside, RandomSource random) {
		return d == support(s) && !canSurvive(s, level, pos) ? Blocks.AIR.defaultBlockState() : s;
	}

	@Override
	protected VoxelShape getShape(BlockState s, BlockGetter level, BlockPos pos, CollisionContext c) {
		return hold == Hold.CEILING ? HANGING : SMALL;
	}

	@Override
	public void animateTick(BlockState s, Level level, BlockPos pos, RandomSource random) {
		if (hold != Hold.CEILING || random.nextInt(4) != 0) return;
		level.addParticle(ParticleTypes.SMALL_FLAME, pos.getX() + (random.nextBoolean() ? 0.15 : 0.85), pos.getY() + 0.62, pos.getZ() + (random.nextBoolean() ? 0.15 : 0.85), 0, 0, 0);
	}
}

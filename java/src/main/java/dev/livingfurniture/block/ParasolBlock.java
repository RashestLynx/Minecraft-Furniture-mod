package dev.livingfurniture.block;

import com.mojang.serialization.MapCodec;
import net.minecraft.core.BlockPos;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/** Two blocks tall like a floor lamp. A click on either folds it up or opens it. */
public class ParasolBlock extends FloorLampBlock {
	public static final BooleanProperty OPEN = BlockStateProperties.OPEN;
	private static final VoxelShape LOWER = Shapes.or(Block.box(4, 0, 4, 12, 2, 12), Block.box(7, 2, 7, 9, 16, 9));
	/** The cloth is wider than a block, but only its middle can be touched. */
	private static final VoxelShape SPREAD = Shapes.or(Block.box(7, 0, 7, 9, 16, 9), Block.box(0, 16, 0, 16, 22, 16)), FOLDED = Block.box(5.5, 0, 5.5, 10.5, 23, 10.5);

	public ParasolBlock(Properties props) {
		super(props);
	}

	@Override
	protected MapCodec<? extends Block> codec() {
		return simpleCodec(ParasolBlock::new);
	}

	@Override
	protected BooleanProperty on() {
		return OPEN;
	}

	@Override
	protected SoundEvent click() {
		return SoundEvents.WOOL_PLACE;
	}

	@Override
	protected VoxelShape getShape(BlockState s, BlockGetter level, BlockPos pos, CollisionContext c) {
		return s.getValue(HALF) == DoubleBlockHalf.LOWER ? LOWER : s.getValue(OPEN) ? SPREAD : FOLDED;
	}
}

package dev.livingfurniture.home;

import com.mojang.serialization.MapCodec;
import dev.livingfurniture.block.StorageBlock;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.BaseEntityBlock;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/** A clay pot with 27 slots. Its lid is off while somebody looks inside. */
public class PotBlock extends StorageBlock {
	private static final VoxelShape SHAPE = Block.box(2, 0, 2, 14, 16, 14);

	public PotBlock(Properties props) {
		super(props);
	}

	@Override
	protected MapCodec<? extends BaseEntityBlock> codec() {
		return simpleCodec(PotBlock::new);
	}

	@Override
	public int slower() {
		return 1;
	}

	@Override
	protected VoxelShape getShape(BlockState s, BlockGetter level, BlockPos pos, CollisionContext c) {
		return SHAPE;
	}

	@Override
	protected VoxelShape getCollisionShape(BlockState s, BlockGetter level, BlockPos pos, CollisionContext c) {
		return SHAPE;
	}
}

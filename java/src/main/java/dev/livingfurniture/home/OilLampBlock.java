package dev.livingfurniture.home;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

public class OilLampBlock extends Block {
	private static final VoxelShape SHAPE = box(4, 0, 4, 14, 4, 12);

	public OilLampBlock(Properties props) {
		super(props);
	}

	@Override
	protected VoxelShape getShape(BlockState s, BlockGetter level, BlockPos pos, CollisionContext c) {
		return SHAPE;
	}

	@Override
	public void animateTick(BlockState s, Level level, BlockPos pos, RandomSource random) {
		if (random.nextInt(3) == 0) level.addParticle(ParticleTypes.SMOKE, pos.getX() + 0.8, pos.getY() + 0.5, pos.getZ() + 0.5, 0, 0, 0);
	}
}

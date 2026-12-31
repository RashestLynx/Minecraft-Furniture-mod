package dev.livingfurniture.block;

import com.mojang.serialization.MapCodec;
import net.minecraft.world.level.block.BaseEntityBlock;
import net.minecraft.world.phys.shapes.VoxelShape;

/** Cooks like a stove. Its lid stands open while somebody looks inside. */
public class GrillBlock extends StoveBlock {
	private final VoxelShape shape;

	public GrillBlock(Properties props, VoxelShape shape) {
		super(props, shape);
		this.shape = shape;
	}

	@Override
	protected MapCodec<? extends BaseEntityBlock> codec() {
		return simpleCodec(p -> new GrillBlock(p, shape));
	}
}

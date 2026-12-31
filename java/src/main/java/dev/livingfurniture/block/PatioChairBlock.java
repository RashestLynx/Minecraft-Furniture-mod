package dev.livingfurniture.block;

import com.mojang.serialization.MapCodec;
import net.minecraft.world.item.DyeColor;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/** Wicker with a cushion. A click with a dye colors the cushion. */
public class PatioChairBlock extends ArmchairBlock {
	private static final VoxelShape SHAPE = Shapes.or(Block.box(1, 0, 1.5, 15, 8.5, 15), Block.box(1, 6, 11, 15, 18, 15), Block.box(1, 6, 2, 3, 11, 13), Block.box(13, 6, 2, 15, 11, 13));

	public PatioChairBlock(Properties props) {
		super(props, 8, SHAPE);
	}

	@Override
	protected Block in(DyeColor c) {
		return ModBlocks.patioChair(c);
	}

	@Override
	protected MapCodec<? extends HorizontalDirectionalBlock> codec() {
		return simpleCodec(PatioChairBlock::new);
	}
}

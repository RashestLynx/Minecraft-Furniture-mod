package dev.livingfurniture.home;

import net.minecraft.core.BlockPos;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.EntityBlock;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/** A trunk, a basket or a clay vessel: opens like a chest. */
public class KeepBlock extends Block implements EntityBlock {
	public final int rows;
	private final VoxelShape shape;

	public KeepBlock(Properties props, int rows, VoxelShape shape) {
		super(props);
		this.rows = rows;
		this.shape = shape;
	}

	@Override
	public BlockEntity newBlockEntity(BlockPos pos, BlockState s) {
		return new KeepEntity(pos, s);
	}

	@Override
	protected VoxelShape getShape(BlockState s, BlockGetter level, BlockPos pos, CollisionContext c) {
		return shape;
	}

	@Override
	protected InteractionResult useWithoutItem(BlockState s, Level level, BlockPos pos, Player player, BlockHitResult hit) {
		if (!level.isClientSide() && level.getBlockEntity(pos) instanceof KeepEntity k && player.openMenu(k).isPresent())
			level.playSound(null, pos, SoundEvents.BARREL_OPEN, SoundSource.BLOCKS, 0.35F, 1.4F);
		return InteractionResult.SUCCESS;
	}
}

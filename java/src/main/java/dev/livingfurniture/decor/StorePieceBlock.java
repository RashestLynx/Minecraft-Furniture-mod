package dev.livingfurniture.decor;

import dev.livingfurniture.block.StorageEntity;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.Containers;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.EntityBlock;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;

/** A decoration with 27 slots inside, kept in the first of its blocks. */
public class StorePieceBlock extends PieceBlock implements EntityBlock {
	StorePieceBlock(Properties props, Spec s) {
		super(props, s);
	}

	@Override
	public BlockEntity newBlockEntity(BlockPos pos, BlockState s) {
		return partOf(s) == 0 ? new StorageEntity(pos, s) : null;
	}

	@Override
	protected InteractionResult useWithoutItem(BlockState s, Level level, BlockPos pos, Player player, BlockHitResult hit) {
		if (!level.isClientSide() && level.getBlockEntity(first(s, pos)) instanceof StorageEntity box) player.openMenu(box);
		return InteractionResult.SUCCESS;
	}

	/** The door as people see it, on all of its blocks. */
	public void setOpen(Level level, BlockPos pos, BlockState s, boolean open) {
		if (spec.toggle == null) return;
		for (BlockPos p : whole(s, level, pos)) level.setBlock(p, level.getBlockState(p).setValue(toggle(spec), open), UPDATE_CLIENTS);
	}

	@Override
	protected void tick(BlockState s, ServerLevel level, BlockPos pos, RandomSource random) {
		if (level.getBlockEntity(pos) instanceof StorageEntity box) box.recheckOpen();
	}

	@Override
	protected void affectNeighborsAfterRemoval(BlockState s, ServerLevel level, BlockPos pos, boolean moved) {
		Containers.updateNeighboursAfterDestroy(s, level, pos);
	}

	@Override
	protected boolean hasAnalogOutputSignal(BlockState s) {
		return true;
	}

	@Override
	protected int getAnalogOutputSignal(BlockState s, Level level, BlockPos pos, Direction side) {
		return AbstractContainerMenu.getRedstoneSignalFromBlockEntity(level.getBlockEntity(first(s, pos)));
	}
}

package dev.livingfurniture.home;

import net.minecraft.core.BlockPos;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;

public class CrateBlock extends HandBlock {
	public CrateBlock(Properties props) {
		super(props);
	}

	@Override
	public BlockEntity newBlockEntity(BlockPos pos, BlockState s) {
		return new CrateEntity(pos, s);
	}

	@Override
	protected void click(BlockState s, Level level, BlockPos pos, Player player, ItemStack held, BlockHitResult hit) {
		if (level.getBlockEntity(pos) instanceof CrateEntity c) c.click(player, held);
	}
}

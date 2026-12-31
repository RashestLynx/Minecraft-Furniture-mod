package dev.livingfurniture.home;

import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.protocol.game.ClientboundBlockEntityDataPacket;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockState;

import java.util.List;

/** What lies in one of those. Everybody around sees it. */
public abstract class HandEntity extends BlockEntity {
	protected HandEntity(BlockEntityType<?> type, BlockPos pos, BlockState s) {
		super(type, pos, s);
	}

	/** In piles no larger than they may be. */
	protected abstract List<ItemStack> contents();

	protected void changed(SoundEvent sound, float pitch) {
		setChanged();
		if (level == null) return;
		level.playSound(null, worldPosition, sound, SoundSource.BLOCKS, 0.7F, pitch);
		level.sendBlockUpdated(worldPosition, getBlockState(), getBlockState(), Block.UPDATE_ALL);
	}

	protected static void give(Player player, ItemStack s) {
		if (!s.isEmpty() && !player.getInventory().add(s)) player.drop(s, false);
	}

	@Override
	public CompoundTag getUpdateTag(HolderLookup.Provider registries) {
		return saveWithoutMetadata(registries);
	}

	@Override
	public ClientboundBlockEntityDataPacket getUpdatePacket() {
		return ClientboundBlockEntityDataPacket.create(this);
	}

	@Override
	public void preRemoveSideEffects(BlockPos pos, BlockState s) {
		super.preRemoveSideEffects(pos, s);
		if (level != null && !level.isClientSide()) for (ItemStack i : contents()) Block.popResource(level, pos, i.copy());
	}
}

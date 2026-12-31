package dev.livingfurniture.home;

import net.minecraft.core.BlockPos;
import net.minecraft.core.NonNullList;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.ContainerHelper;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;

import java.util.List;

public class DisplayEntity extends HandEntity {
	public final NonNullList<ItemStack> items = NonNullList.withSize(4, ItemStack.EMPTY);

	public DisplayEntity(BlockPos pos, BlockState s) {
		super(Home.DISPLAY, pos, s);
	}

	public boolean rack() {
		return ((DisplayBlock) getBlockState().getBlock()).rack;
	}

	void click(Player player, ItemStack held, int i) {
		ItemStack there = items.get(i);
		if (!there.isEmpty()) {
			items.set(i, ItemStack.EMPTY);
			give(player, there);
		} else if (held.isEmpty()) {
			return;
		} else if (rack() && !held.isDamageableItem()) {
			player.displayClientMessage(Component.translatable("msg.flintfall.tools_only"), true);
			return;
		} else {
			int n = rack() ? 1 : held.getCount();
			items.set(i, held.copyWithCount(n));
			held.consume(n, player);
		}
		changed(SoundEvents.ITEM_FRAME_ADD_ITEM, 1);
	}

	@Override
	protected List<ItemStack> contents() {
		return items.stream().filter(s -> !s.isEmpty()).toList();
	}

	@Override
	protected void saveAdditional(ValueOutput out) {
		super.saveAdditional(out);
		ContainerHelper.saveAllItems(out, items);
	}

	@Override
	protected void loadAdditional(ValueInput in) {
		super.loadAdditional(in);
		items.clear();
		ContainerHelper.loadAllItems(in, items);
	}
}

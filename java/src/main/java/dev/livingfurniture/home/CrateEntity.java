package dev.livingfurniture.home;

import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;

import java.util.ArrayList;
import java.util.List;

/** Holds 32 stacks of one kind of item. */
public class CrateEntity extends HandEntity {
	public static final int STACKS = 32;
	public ItemStack kind = ItemStack.EMPTY;
	public int count;

	public CrateEntity(BlockPos pos, BlockState s) {
		super(Home.CRATES, pos, s);
	}

	/** What is held goes in. An empty hand takes a stack out, or a single one when sneaking. */
	void click(Player player, ItemStack held) {
		if (!held.isEmpty() && (kind.isEmpty() || ItemStack.isSameItemSameComponents(kind, held)) && held.getItem().canFitInsideContainerItems()) {
			if (kind.isEmpty()) kind = held.copyWithCount(1);
			int n = Math.min(held.getCount(), room() - count);
			count += n;
			held.consume(n, player);
		} else if (held.isEmpty() && count > 0) {
			int n = player.isSecondaryUseActive() ? 1 : Math.min(kind.getMaxStackSize(), count);
			give(player, kind.copyWithCount(n));
			count -= n;
			if (count == 0) kind = ItemStack.EMPTY;
		}
		changed(SoundEvents.WOOD_HIT, 1.2F);
		player.displayClientMessage(kind.isEmpty() ? Component.translatable("msg.flintfall.crate_empty") : Component.translatable("msg.flintfall.crate", kind.getHoverName(), count, room()), true);
	}

	private int room() {
		return kind.getMaxStackSize() * STACKS;
	}

	@Override
	protected List<ItemStack> contents() {
		List<ItemStack> all = new ArrayList<>();
		for (int left = count; left > 0; left -= kind.getMaxStackSize()) all.add(kind.copyWithCount(Math.min(left, kind.getMaxStackSize())));
		return all;
	}

	@Override
	protected void saveAdditional(ValueOutput out) {
		super.saveAdditional(out);
		out.store("kind", ItemStack.OPTIONAL_CODEC, kind);
		out.putInt("count", count);
	}

	@Override
	protected void loadAdditional(ValueInput in) {
		super.loadAdditional(in);
		kind = in.read("kind", ItemStack.OPTIONAL_CODEC).orElse(ItemStack.EMPTY);
		count = kind.isEmpty() ? 0 : in.getIntOr("count", 0);
	}
}

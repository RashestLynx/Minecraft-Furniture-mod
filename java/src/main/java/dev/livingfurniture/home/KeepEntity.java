package dev.livingfurniture.home;

import net.minecraft.core.BlockPos;
import net.minecraft.core.NonNullList;
import net.minecraft.network.chat.Component;
import net.minecraft.world.ContainerHelper;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.ChestMenu;
import net.minecraft.world.inventory.MenuType;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.entity.BaseContainerBlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;

public class KeepEntity extends BaseContainerBlockEntity {
	private NonNullList<ItemStack> items;

	public KeepEntity(BlockPos pos, BlockState s) {
		super(Home.KEEPS, pos, s);
		items = NonNullList.withSize(getContainerSize(), ItemStack.EMPTY);
	}

	private int rows() {
		return ((KeepBlock) getBlockState().getBlock()).rows;
	}

	@Override
	public int getContainerSize() {
		return rows() * 9;
	}

	@Override
	protected Component getDefaultName() {
		return getBlockState().getBlock().getName();
	}

	@Override
	protected NonNullList<ItemStack> getItems() {
		return items;
	}

	@Override
	protected void setItems(NonNullList<ItemStack> all) {
		items = all;
	}

	@Override
	protected AbstractContainerMenu createMenu(int id, Inventory inventory) {
		return new ChestMenu(switch (rows()) {
			case 1 -> MenuType.GENERIC_9x1;
			case 3 -> MenuType.GENERIC_9x3;
			default -> MenuType.GENERIC_9x6;
		}, id, inventory, this, rows());
	}

	@Override
	protected void saveAdditional(ValueOutput out) {
		super.saveAdditional(out);
		ContainerHelper.saveAllItems(out, items);
	}

	@Override
	protected void loadAdditional(ValueInput in) {
		super.loadAdditional(in);
		items = NonNullList.withSize(getContainerSize(), ItemStack.EMPTY);
		ContainerHelper.loadAllItems(in, items);
	}
}

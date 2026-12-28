package dev.livingfurniture.cold;

import net.minecraft.core.BlockPos;
import net.minecraft.world.Containers;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;


/** What burns in a heater. */
public class HeaterEntity extends BlockEntity {
	/** Ticks one coal burns, by how hard winter is, and how many fit. */
	private static final int[] COAL = {24000, 48000, 24000, 12000};
	private static final int MOST = 9;
	private int fuel;

	public HeaterEntity(BlockPos pos, BlockState s) {
		super(Cold.HEATER_ENTITY, pos, s);
	}

	public int fuel() {
		return fuel;
	}

	private static int one() {
		return COAL[Seasons.harsh()];
	}

	/** A block of coal fits into an empty one, and whatever was still glowing in there does not count. */
	boolean add(int coals) {
		HeaterEntity other = other();
		int halves = other == null ? 1 : 2;
		if (lasts() * halves + coals * one() >= (MOST * halves + 1) * one()) return false;
		HeaterEntity low = other != null && other.fuel < fuel ? other : this;
		low.fuel += coals * one();
		low.setChanged();
		return true;
	}

	/** The other half of a long heater. */
	private HeaterEntity other() {
		net.minecraft.core.Direction d = HeaterBlock.partner(getBlockState());
		return d != null && level != null && level.getBlockEntity(worldPosition.relative(d)) instanceof HeaterEntity h ? h : null;
	}

	/** How many more ticks it burns. Both halves of a long one burn coal. */
	public int lasts() {
		HeaterEntity other = other();
		return other == null ? fuel : (fuel + other.fuel) / 2;
	}

	static void burn(Level level, BlockPos pos, BlockState s, HeaterEntity heater) {
		if (heater.fuel <= 1) {
			// An empty half gets half of what the other one has.
			HeaterEntity other = heater.other();
			int half = other == null ? 0 : other.fuel / 2;
			if (half > 1) {
				other.fuel -= half;
				heater.fuel += half;
			}
		}
		heater.fuel--;
		if (level.getGameTime() % 10 == 0) {
			heater.setChanged();
			glow(level, pos);
		}
		if (heater.fuel <= 0) {
			heater.fuel = 0;
			HeaterBlock.turn(level, pos, s, false);
		}
	}

	/** It says so again twice a second, for as long as it burns. */
	public static void glow(Level level, BlockPos pos) {
		Seasons.glow(level, pos, HeaterBlock.partner(level.getBlockState(pos)) != null);
	}

	/** The coal that was not burned yet falls out. */
	@Override
	public void preRemoveSideEffects(BlockPos pos, BlockState s) {
		super.preRemoveSideEffects(pos, s);
		int left = fuel / one();
		if (level != null && left > 0) Containers.dropItemStack(level, pos.getX(), pos.getY(), pos.getZ(), new ItemStack(Items.COAL, left));
	}

	@Override
	protected void saveAdditional(ValueOutput out) {
		super.saveAdditional(out);
		out.putInt("fuel", fuel);
	}

	@Override
	protected void loadAdditional(ValueInput in) {
		super.loadAdditional(in);
		fuel = in.getIntOr("fuel", 0);
	}
}

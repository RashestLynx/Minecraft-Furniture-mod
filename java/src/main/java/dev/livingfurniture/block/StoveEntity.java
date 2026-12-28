package dev.livingfurniture.block;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.ItemTags;
import net.minecraft.world.Container;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.crafting.RecipeType;
import net.minecraft.world.item.crafting.SingleRecipeInput;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.function.ToIntFunction;

/** Cooks what lies in it, while nobody has it open: dishes first, then whatever is raw. */
public class StoveEntity extends StorageEntity {
	/** Ticks between two looks. */
	private static final int LOOK = 20;
	/** How many things the fire still cooks, and how far this one is. */
	protected int heat;
	private int done;

	/** What comes out, and how much of which slot goes into it. */
	public record Job(ItemStack out, int[] take) {
	}

	public StoveEntity(BlockPos pos, BlockState s) {
		this(ModBlocks.STOVES, pos, s);
	}

	protected StoveEntity(net.minecraft.world.level.block.entity.BlockEntityType<?> type, BlockPos pos, BlockState s) {
		super(type, pos, s);
	}

	protected int burns(ItemStack s) {
		return fuel(s);
	}

	/** How many things one piece of this cooks. */
	public static int fuel(ItemStack s) {
		if (s.is(Items.COAL) || s.is(Items.CHARCOAL)) return 8;
		if (s.is(Items.COAL_BLOCK)) return 80;
		if (s.is(Items.BLAZE_ROD)) return 12;
		if (s.is(Items.DRIED_KELP_BLOCK)) return 20;
		return s.is(ItemTags.LOGS_THAT_BURN) ? 2 : 0;
	}

	public static void tick(Level level, BlockPos pos, BlockState s, StoveEntity stove) {
		if ((level.getGameTime() + pos.asLong()) % LOOK == 0) stove.look((ServerLevel) level, pos, s);
	}

	public void look(ServerLevel level, BlockPos pos, BlockState s) {
		if (s.getValue(StorageBlock.OPEN)) return;
		Job job = job(level);
		boolean on = job != null && fire(job);
		if (s.getValue(StoveBlock.LIT) != glows(on)) level.setBlock(pos, s.setValue(StoveBlock.LIT, glows(on)), Block.UPDATE_ALL);
		if (!on) {
			done = 0;
			return;
		}
		if (++done < looks()) {
			setChanged();
			return;
		}
		done = 0;
		for (int i = 0; i < job.take.length; i++) if (job.take[i] > 0) getItems().get(i).shrink(job.take[i]);
		put(job.out);
		finish(level, job);
		setChanged();
		level.playSound(null, pos, SoundEvents.FIRE_EXTINGUISH, SoundSource.BLOCKS, 0.2F, 1.8F);
	}

	/** Looks until something is done: five seconds, twice as fast as a furnace. */
	protected int looks() {
		return 5;
	}

	/** Whether it looks as if it is on. */
	protected boolean glows(boolean working) {
		return working;
	}

	/** Whether there is a fire for this, with new fuel on it if it has gone out. */
	protected boolean fire(Job job) {
		if (heat == 0) heat = light(job, this::burns);
		return heat > 0;
	}

	/** One thing is done. */
	protected void finish(ServerLevel level, Job job) {
		heat--;
	}

	/** Burns one piece of fuel, but nothing that the job itself needs. */
	protected final int light(Job job, ToIntFunction<ItemStack> burns) {
		List<ItemStack> in = getItems();
		for (int i = 0; i < in.size(); i++) {
			ItemStack one = in.get(i);
			int n = burns.applyAsInt(one);
			if (n == 0 || one.getCount() <= job.take[i]) continue;
			ItemStack rest = one.getItem().getCraftingRemainder();
			one.shrink(1);
			if (one.isEmpty() && !rest.isEmpty()) in.set(i, rest.copy());
			return n;
		}
		return 0;
	}

	/** For whoever works at it: whether somebody has it open, whether there is something in it to cook, and a fire for that. */
	public boolean isOpen() {
		return getBlockState().getValue(StorageBlock.OPEN);
	}

	public boolean cooks(ServerLevel level) {
		return job(level) != null;
	}

	public boolean burns() {
		return heat > 0 || getItems().stream().anyMatch(s -> burns(s) > 0);
	}

	/** What to bring from there for the best that can be made of it: a dish up to four times, or up to 16 of something raw. */
	public Map<Item, Integer> shopping(ServerLevel level, Container from) {
		List<ItemStack> in = new ArrayList<>();
		for (int i = 0; from != null && i < from.getContainerSize(); i++) in.add(from.getItem(i));
		Map<Item, Integer> list = new LinkedHashMap<>();
		for (Meals.Meal m : Meals.ALL) {
			int[] take = new int[in.size()];
			for (int times = 0; times < 4; times++) {
				int[] more = take.clone();
				if (!m.needs().stream().allMatch(n -> gather(in, n, more))) break;
				take = more;
			}
			for (int i = 0; i < take.length; i++) if (take[i] > 0) list.merge(in.get(i).getItem(), take[i], Integer::sum);
			if (!list.isEmpty()) return list;
		}
		for (ItemStack raw : in) {
			if (raw.isEmpty() || fuel(raw) > 0 || level.recipeAccess().getRecipeFor(RecipeType.SMOKING, new SingleRecipeInput(raw), level).isEmpty()) continue;
			list.put(raw.getItem(), Math.min(16, raw.getCount()));
			return list;
		}
		return list;
	}

	protected Job job(ServerLevel level) {
		List<ItemStack> in = getItems();
		for (Meals.Meal m : Meals.ALL) {
			int[] take = new int[in.size()];
			if (m.needs().stream().allMatch(n -> gather(in, n, take))) {
				Job j = new Job(new ItemStack(m.dish()), take);
				if (fits(j)) return j;
			}
		}
		for (int i = 0; i < in.size(); i++) {
			ItemStack raw = in.get(i);
			// Wood is for the fire, and what is no food is not for a kitchen.
			if (raw.isEmpty() || fuel(raw) > 0) continue;
			SingleRecipeInput one = new SingleRecipeInput(raw);
			var recipe = level.recipeAccess().getRecipeFor(RecipeType.SMOKING, one, level);
			if (recipe.isEmpty()) continue;
			int[] take = new int[in.size()];
			take[i] = 1;
			Job j = new Job(recipe.get().value().assemble(one, level.registryAccess()), take);
			if (fits(j)) return j;
		}
		return null;
	}

	protected static boolean gather(List<ItemStack> in, Meals.Need need, int[] take) {
		int left = need.count();
		for (int i = 0; i < take.length && left > 0; i++) {
			if (!need.is(in.get(i))) continue;
			int n = Math.min(left, in.get(i).getCount() - take[i]);
			take[i] += n;
			left -= n;
		}
		return left == 0;
	}

	/** Whether there is a place for it once what goes in is gone. */
	protected boolean fits(Job j) {
		List<ItemStack> in = getItems();
		for (int i = 0; i < in.size(); i++) if (in.get(i).getCount() == j.take[i] || joins(in.get(i), j.out)) return true;
		return false;
	}

	private static boolean joins(ItemStack a, ItemStack b) {
		return ItemStack.isSameItemSameComponents(a, b) && a.getCount() + b.getCount() <= a.getMaxStackSize();
	}

	/** False if there is no room. */
	protected boolean put(ItemStack out) {
		List<ItemStack> in = getItems();
		for (ItemStack i : new ArrayList<>(in)) if (joins(i, out)) {
			i.grow(out.getCount());
			return true;
		}
		for (int i = 0; i < in.size(); i++) if (in.get(i).isEmpty()) {
			in.set(i, out);
			return true;
		}
		return false;
	}

	@Override
	protected void saveAdditional(ValueOutput out) {
		super.saveAdditional(out);
		out.putInt("heat", heat);
	}

	@Override
	protected void loadAdditional(ValueInput in) {
		super.loadAdditional(in);
		heat = in.getIntOr("heat", 0);
	}
}

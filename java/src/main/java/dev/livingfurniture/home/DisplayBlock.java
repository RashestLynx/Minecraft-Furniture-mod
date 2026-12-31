package dev.livingfurniture.home;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/** A shelf or a tool rack: four places, and everybody sees what is in them. */
public class DisplayBlock extends HandBlock {
	/** Only for tools and weapons, and thin enough to walk through. */
	public final boolean rack;

	public DisplayBlock(Properties props, boolean rack) {
		super(props);
		this.rack = rack;
	}

	@Override
	public BlockEntity newBlockEntity(BlockPos pos, BlockState s) {
		return new DisplayEntity(pos, s);
	}

	@Override
	protected VoxelShape getShape(BlockState s, BlockGetter level, BlockPos pos, CollisionContext c) {
		int d = rack ? 3 : 8;
		return switch (s.getValue(FACING)) {
			case NORTH -> box(0, 0, 16 - d, 16, 16, 16);
			case SOUTH -> box(0, 0, 0, 16, 16, d);
			case WEST -> box(16 - d, 0, 0, 16, 16, 16);
			default -> box(0, 0, 0, d, 16, 16);
		};
	}

	@Override
	protected VoxelShape getCollisionShape(BlockState s, BlockGetter level, BlockPos pos, CollisionContext c) {
		return rack ? Shapes.empty() : getShape(s, level, pos, c);
	}

	/** Left and right, below and above, seen from the front. */
	@Override
	protected void click(BlockState s, Level level, BlockPos pos, Player player, ItemStack held, BlockHitResult hit) {
		if (!(level.getBlockEntity(pos) instanceof DisplayEntity d)) return;
		Vec3 at = hit.getLocation().subtract(Vec3.atCenterOf(pos));
		Direction side = s.getValue(FACING).getCounterClockWise();
		d.click(player, held, (at.x * side.getStepX() + at.z * side.getStepZ() > 0 ? 1 : 0) + (at.y > 0 ? 2 : 0));
	}
}

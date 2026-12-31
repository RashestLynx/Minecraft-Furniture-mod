package dev.livingfurniture.home;

import com.mojang.serialization.MapCodec;
import dev.livingfurniture.cold.Cold;
import net.fabricmc.fabric.api.itemgroup.v1.ItemGroupEvents;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.CreativeModeTabs;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.ScheduledTickAccess;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.level.material.PushReaction;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

import java.util.Map;

/** Ochre and charcoal on a wall. Facing is where one looks at it from. From the Stone Age Mod, with its name from there. */
public class CavePainting extends HorizontalDirectionalBlock {
	public static final int DESIGNS = 8;
	public static final IntegerProperty DESIGN = IntegerProperty.create("design", 0, DESIGNS - 1);
	private static final Map<Direction, VoxelShape> SHAPES = Shapes.rotateHorizontal(Block.box(0, 0, 15, 16, 16, 16));

	public static final Block BLOCK = Blocks.register(ResourceKey.create(Registries.BLOCK, Cold.id("cave_painting")), CavePainting::new,
		BlockBehaviour.Properties.of().instabreak().sound(SoundType.POINTED_DRIPSTONE).noCollision().noOcclusion().noLootTable().pushReaction(PushReaction.DESTROY));
	public static final Item PAINT = Items.registerItem(ResourceKey.create(Registries.ITEM, Cold.id("cave_paint")), Paint::new, new Item.Properties().durability(16));

	public CavePainting(Properties props) {
		super(props);
		registerDefaultState(defaultBlockState().setValue(FACING, Direction.NORTH).setValue(DESIGN, 0));
	}

	public static void init() {
		ItemGroupEvents.modifyEntriesEvent(CreativeModeTabs.TOOLS_AND_UTILITIES).register(e -> e.accept(PAINT));
	}

	@Override
	protected MapCodec<? extends HorizontalDirectionalBlock> codec() {
		return simpleCodec(CavePainting::new);
	}

	@Override
	protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) {
		b.add(FACING, DESIGN);
	}

	@Override
	protected VoxelShape getShape(BlockState s, BlockGetter level, BlockPos pos, CollisionContext c) {
		return SHAPES.get(s.getValue(FACING));
	}

	@Override
	protected boolean canSurvive(BlockState s, LevelReader level, BlockPos pos) {
		Direction to = s.getValue(FACING);
		BlockPos wall = pos.relative(to.getOpposite());
		return level.getBlockState(wall).isFaceSturdy(level, wall, to);
	}

	@Override
	protected BlockState updateShape(BlockState s, LevelReader level, ScheduledTickAccess ticks, BlockPos pos, Direction side, BlockPos other, BlockState now, RandomSource random) {
		return side == s.getValue(FACING).getOpposite() && !canSurvive(s, level, pos) ? Blocks.AIR.defaultBlockState() : super.updateShape(s, level, ticks, pos, side, other, now, random);
	}

	/** Paints on a wall. Used on a painting it paints the next one over it. */
	public static class Paint extends Item {
		public Paint(Properties props) {
			super(props);
		}

		@Override
		public InteractionResult useOn(UseOnContext c) {
			Level level = c.getLevel();
			BlockPos at = c.getClickedPos();
			BlockState s = level.getBlockState(at);
			if (s.is(BLOCK)) s = s.cycle(DESIGN);
			else {
				Direction side = c.getClickedFace();
				if (side.getAxis().isVertical()) return InteractionResult.PASS;
				if (!s.canBeReplaced()) at = at.relative(side);
				s = BLOCK.defaultBlockState().setValue(FACING, side).setValue(DESIGN, level.getRandom().nextInt(DESIGNS));
				if (!level.getBlockState(at).canBeReplaced() || !level.getFluidState(at).isEmpty() || !s.canSurvive(level, at)) return InteractionResult.PASS;
			}
			if (level.isClientSide()) return InteractionResult.SUCCESS;
			level.setBlockAndUpdate(at, s);
			level.playSound(null, at, SoundEvents.BRUSH_GENERIC, SoundSource.BLOCKS, 1, 0.9F);
			if (c.getPlayer() != null) c.getItemInHand().hurtAndBreak(1, c.getPlayer(), c.getHand() == InteractionHand.MAIN_HAND ? EquipmentSlot.MAINHAND : EquipmentSlot.OFFHAND);
			return InteractionResult.SUCCESS_SERVER;
		}
	}
}

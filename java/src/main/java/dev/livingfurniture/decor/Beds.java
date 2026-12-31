package dev.livingfurniture.decor;

import net.fabricmc.fabric.api.entity.event.v1.EntitySleepEvents;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.vehicle.DismountHelper;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.storage.LevelData;
import net.minecraft.world.phys.Vec3;

/** Beds of ours are as good as the game's own: one sleeps in them, and wakes up beside them. */
class Beds {
	static void init() {
		EntitySleepEvents.ALLOW_BED.register((who, pos, s, vanilla) -> isBed(s) ? InteractionResult.SUCCESS : InteractionResult.PASS);
		EntitySleepEvents.MODIFY_SLEEPING_DIRECTION.register((who, pos, d) -> {
			BlockState s = who.level().getBlockState(pos);
			return isBed(s) ? s.getValue(PieceBlock.FACING).getOpposite() : d;
		});
		EntitySleepEvents.SET_BED_OCCUPATION_STATE.register((who, pos, s, occupied) -> isBed(who.level().getBlockState(pos)));
		EntitySleepEvents.MODIFY_WAKE_UP_POSITION.register((who, pos, s, to) -> {
			BlockState bed = who.level().getBlockState(pos);
			if (!isBed(bed)) return to;
			Vec3 beside = beside(who.level(), pos, bed);
			return beside == null ? Vec3.atBottomCenterOf(pos.above()) : beside;
		});
	}

	private static boolean isBed(BlockState s) {
		return s.getBlock() instanceof PieceBlock p && p.spec.sleep != null;
	}

	/** Room to stand next to the bed: at the pillow first, then at the foot. */
	private static Vec3 beside(Level level, BlockPos pillow, BlockState s) {
		Direction f = s.getValue(PieceBlock.FACING);
		for (int dy : new int[]{0, -1, 1, -2}) for (BlockPos p : new BlockPos[]{pillow, pillow.relative(f)}) for (Direction d : new Direction[]{f.getClockWise(), f.getCounterClockWise()}) {
			Vec3 to = DismountHelper.findSafeDismountLocation(EntityType.PLAYER, level, p.relative(d).above(dy), true);
			if (to != null) return to;
		}
		return DismountHelper.findSafeDismountLocation(EntityType.PLAYER, level, pillow.relative(f, 2), true);
	}

	static void sleep(ServerPlayer player, BlockPos pillow, BlockState s) {
		player.startSleepInBed(pillow).ifLeft(problem -> {
			if (problem.message() != null) player.displayClientMessage(problem.message(), true);
		});
		// The game only comes back to beds it knows, so we give it the place beside this one.
		ServerPlayer.RespawnConfig at = player.getRespawnConfig();
		Vec3 to = at != null && at.respawnData().pos().equals(pillow) ? beside(player.level(), pillow, s) : null;
		if (to != null) player.setRespawnPosition(new ServerPlayer.RespawnConfig(LevelData.RespawnData.of(player.level().dimension(), BlockPos.containing(to), s.getValue(PieceBlock.FACING).toYRot(), 0), true), false);
	}
}

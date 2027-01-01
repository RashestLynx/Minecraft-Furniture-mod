package dev.livingfurniture.decor;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.JukeboxSong;
import net.minecraft.world.item.JukeboxSongs;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.LevelEvent;
import net.minecraft.world.phys.Vec3;

import java.util.List;

/** The pieces that do more than open or light up. */
class Plays {
	private static final int[] WHITE_KEYS = {0, 2, 4, 5, 7, 9, 11};
	private static final List<ResourceKey<JukeboxSong>> RECORDS = List.of(JukeboxSongs.CAT, JukeboxSongs.BLOCKS, JukeboxSongs.CHIRP, JukeboxSongs.FAR, JukeboxSongs.MALL);
	private static final List<ResourceKey<JukeboxSong>> STATIONS = List.of(JukeboxSongs.CAT, JukeboxSongs.BLOCKS, JukeboxSongs.STAL, JukeboxSongs.MELLOHI, JukeboxSongs.OTHERSIDE);
	private static final List<Item> SNACKS = List.of(Items.COOKIE, Items.APPLE, Items.BAKED_POTATO, Items.PUMPKIN_PIE, Items.DRIED_KELP, Items.HONEY_BOTTLE, Items.SWEET_BERRIES, Items.GOLDEN_CARROT);

	/** The note under the finger: two octaves, the low ones to the left of whoever sits there. x runs from 0 to 2 along the piano. */
	static void piano(Level level, BlockPos pos, double x) {
		int key = Math.clamp((int) ((30 - x * 16) / 2), 0, 13), note = WHITE_KEYS[key % 7] + key / 7 * 12;
		level.playSound(null, pos, SoundEvents.NOTE_BLOCK_HARP.value(), SoundSource.RECORDS, 2, (float) Math.pow(2, (note - 12) / 12.0));
	}

	static void record(Level level, BlockPos pos, boolean on) {
		if (on) play(level, pos, RECORDS.get(level.getRandom().nextInt(RECORDS.size())));
		else level.levelEvent(LevelEvent.SOUND_STOP_JUKEBOX_SONG, pos, 0);
	}

	/** Station 1 to 5, or 0 for off. The game itself tells what is playing. */
	static void radio(Level level, BlockPos pos, int station, Player player) {
		level.levelEvent(LevelEvent.SOUND_STOP_JUKEBOX_SONG, pos, 0);
		if (station > 0) play(level, pos, STATIONS.get(station - 1));
		else player.displayClientMessage(Component.literal("Radio off"), true);
	}

	private static void play(Level level, BlockPos pos, ResourceKey<JukeboxSong> song) {
		Registry<JukeboxSong> all = level.registryAccess().lookupOrThrow(Registries.JUKEBOX_SONG);
		level.levelEvent(null, LevelEvent.SOUND_PLAY_JUKEBOX_SONG, pos, all.getId(all.getValue(song)));
	}

	static void dart(Level level, BlockPos pos, Player player) {
		RandomSource r = level.getRandom();
		int n = 1 + r.nextInt(20), luck = r.nextInt(20);
		String said = luck == 0 ? "Bullseye! 50 points" : luck < 3 ? "Triple %d! %d points".formatted(n, n * 3) : luck < 6 ? "Double %d! %d points".formatted(n, n * 2) : luck > 17 ? "You missed the board" : n == 1 ? "1 point" : n + " points";
		player.displayClientMessage(Component.literal(said), true);
		level.playSound(null, pos, SoundEvents.ARROW_HIT, SoundSource.BLOCKS, 0.7F, luck == 0 ? 1.6F : 1.2F);
	}

	static void vend(Level level, BlockPos pos, Direction front, Player player) {
		ItemStack paid = player.getMainHandItem();
		if (!paid.is(Items.EMERALD)) {
			player.displayClientMessage(Component.literal("A snack costs one emerald"), true);
			return;
		}
		paid.consume(1, player);
		Vec3 out = Vec3.atBottomCenterOf(pos).add(front.getStepX() * 0.65, 0.25, front.getStepZ() * 0.65);
		ItemEntity snack = new ItemEntity(level, out.x, out.y, out.z, new ItemStack(SNACKS.get(level.getRandom().nextInt(SNACKS.size()))), front.getStepX() * 0.08, 0.05, front.getStepZ() * 0.08);
		snack.setDefaultPickUpDelay();
		level.addFreshEntity(snack);
		level.playSound(null, pos, SoundEvents.DISPENSER_DISPENSE, SoundSource.BLOCKS, 0.7F, 1.2F);
	}
}

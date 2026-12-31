package dev.livingfurniture.decor;

import com.google.gson.Gson;
import com.google.gson.reflect.TypeToken;
import dev.livingfurniture.LivingFurniture;
import dev.livingfurniture.block.ModBlocks;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour.Properties;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.level.material.PushReaction;

import java.io.IOException;
import java.io.InputStreamReader;
import java.io.Reader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import java.util.Objects;

/** All decorations, from the list that tools/pieces.py writes. */
public class Pieces {
	public static final List<Block> ALL = new ArrayList<>();

	static {
		try (Reader in = new InputStreamReader(Objects.requireNonNull(Pieces.class.getResourceAsStream("/living_furniture_pieces.json")), StandardCharsets.UTF_8)) {
			List<Spec> specs = new Gson().fromJson(in, new TypeToken<List<Spec>>() {
			}.getType());
			for (Spec s : specs) ALL.add(Blocks.register(ResourceKey.create(Registries.BLOCK, LivingFurniture.id(s.id)), p -> PieceBlock.make(p, s), props(s)));
			for (Block b : ALL) if (b instanceof StorePieceBlock) ModBlocks.STORAGE.addSupportedBlock(b);
		} catch (IOException e) {
			throw new IllegalStateException(e);
		}
	}

	private static Properties props(Spec s) {
		SoundType sound = switch (s.sound) {
			case "cloth" -> SoundType.WOOL;
			case "glass" -> SoundType.GLASS;
			case "grass" -> SoundType.GRASS;
			case "stone" -> SoundType.STONE;
			case "metal" -> SoundType.IRON;
			default -> SoundType.WOOD;
		};
		Properties p = Properties.of().mapColor(s.sound.equals("wood") ? MapColor.WOOD : MapColor.WOOL).strength(s.hard, 3).sound(sound).noOcclusion().pushReaction(s.store ? PushReaction.BLOCK : s.cells != null || s.mount != null ? PushReaction.DESTROY : PushReaction.NORMAL);
		if (!s.solid) p.noCollision();
		if (s.burn) p.ignitedByLava();
		if (s.light > 0) p.lightLevel(b -> s.toggle == null || b.getValue(PieceBlock.toggle(s)) ? s.light : 0);
		return p;
	}

	public static void init() {
		Beds.init();
	}
}

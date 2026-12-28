package dev.livingseasons.world;

import net.minecraft.core.BlockPos;
import net.minecraft.world.Container;
import net.minecraft.world.level.Level;

import java.util.ArrayList;
import java.util.List;

/** Stands in for the part of Living Seasons that heaters and fridges talk to, by the same names. Only in the tests. */
public class Links {
	public static final List<String> TOLD = new ArrayList<>();

	public static int harsh() {
		return 2;
	}

	public static void glow(Level level, BlockPos pos, boolean two) {
		TOLD.add((two ? "long " : "one ") + pos.toShortString());
	}

	public static void settle(Container c) {
		TOLD.add("settled");
	}
}

package dev.livingfurniture.cold;

import dev.livingfurniture.LivingFurniture;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.core.BlockPos;
import net.minecraft.world.Container;
import net.minecraft.world.level.Level;
import org.slf4j.LoggerFactory;

import java.lang.invoke.MethodHandle;
import java.lang.invoke.MethodHandles;
import java.lang.invoke.MethodType;

/** What a heater and a fridge have to say to Living Seasons, if it is there. By itself this mod has no winter and no food that spoils. */
class Seasons {
	/** How hard winter is without the seasons: normal. */
	private static final int NORMAL = 2;
	private static MethodHandle harsh, glow, settle;

	static {
		if (present()) try {
			Class<?> c = Class.forName("dev.livingseasons.world.Links");
			var look = MethodHandles.publicLookup();
			harsh = look.findStatic(c, "harsh", MethodType.methodType(int.class));
			glow = look.findStatic(c, "glow", MethodType.methodType(void.class, Level.class, BlockPos.class, boolean.class));
			settle = look.findStatic(c, "settle", MethodType.methodType(void.class, Container.class));
		} catch (ReflectiveOperationException e) {
			harsh = glow = settle = null;
			LoggerFactory.getLogger(LivingFurniture.ID).warn("This version of Living Seasons does not know the heaters and fridges of this one. They will not warm or cool.", e);
		}
	}

	private static boolean present() {
		return FabricLoader.getInstance().isModLoaded("living_seasons") || FabricLoader.getInstance().isModLoaded("living_furniture_test");
	}

	/** 0 to 3: off, easy, normal, hard. */
	static int harsh() {
		if (harsh == null) return NORMAL;
		try {
			return (int) harsh.invokeExact();
		} catch (Throwable e) {
			throw new IllegalStateException(e);
		}
	}

	/** A heater burns here. Two is a long one. */
	static void glow(Level level, BlockPos pos, boolean two) {
		if (glow != null) try {
			glow.invokeExact(level, pos, two);
		} catch (Throwable e) {
			throw new IllegalStateException(e);
		}
	}

	/** Brings the dates of the food in there up to date, before it goes somewhere else. */
	static void settle(Container c) {
		if (settle != null) try {
			settle.invokeExact(c);
		} catch (Throwable e) {
			throw new IllegalStateException(e);
		}
	}
}

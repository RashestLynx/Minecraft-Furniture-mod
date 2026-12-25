package dev.livingfurniture.block;

import dev.livingfurniture.LivingFurniture;
import net.minecraft.core.component.DataComponentType;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.world.item.ItemStack;
import org.slf4j.LoggerFactory;

import java.lang.invoke.MethodHandle;
import java.lang.invoke.MethodHandles;
import java.lang.invoke.MethodType;
import java.util.List;

/**
 * Living Seasons makes food go bad: every piece carries the moment it spoils. This moves that moment for food in the
 * cold. Without Living Seasons, or with one from before food spoiled, nothing here does anything.
 */
class Cooling {
	/** Below this many ticks the food is left alone, so it does not change under the hands of whoever looks at it. */
	private static final int LEAST = 40;
	private static final Identifier SPOILS = Identifier.fromNamespaceAndPath("living_seasons", "spoils");
	private static MethodHandle now, life;
	private static DataComponentType<Long> spoils;
	private static boolean tried;

	@SuppressWarnings("unchecked")
	private static boolean ready() {
		if (!tried) {
			tried = true;
			var type = BuiltInRegistries.DATA_COMPONENT_TYPE.getValue(SPOILS);
			if (type != null) try {
				Class<?> c = Class.forName("dev.livingseasons.world.Spoilage");
				var look = MethodHandles.publicLookup();
				now = look.findStaticGetter(c, "now", long.class);
				life = look.findStatic(c, "life", MethodType.methodType(long.class, ItemStack.class));
				spoils = (DataComponentType<Long>) type;
			} catch (ReflectiveOperationException e) {
				LoggerFactory.getLogger(LivingFurniture.ID).warn("This version of Living Seasons keeps its food differently. Fridges will not cool.", e);
			}
		}
		return spoils != null;
	}

	/** Brings the dates up to date. Returns when that was, for the next time. */
	static long settle(List<ItemStack> items, long looked, int slower) {
		if (!ready()) return looked;
		try {
			long t = (long) now.invokeExact();
			if (looked < 0 || looked > t) return t;
			if (t - looked <= LEAST) return looked;
			long back = (t - looked) * (slower - 1) / slower;
			for (ItemStack s : items) {
				Long until = s.get(spoils);
				if (until != null) s.set(spoils, Math.min(until + back, t + Math.max((long) life.invokeExact(s), 1)));
			}
			return t;
		} catch (Throwable e) {
			throw new IllegalStateException("Living Seasons' food could not be read", e);
		}
	}
}

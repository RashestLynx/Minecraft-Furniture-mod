package dev.livingseasons.world;

import com.mojang.serialization.Codec;
import net.fabricmc.api.ModInitializer;
import net.minecraft.core.Registry;
import net.minecraft.core.component.DataComponentType;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.resources.Identifier;
import net.minecraft.world.item.ItemStack;

/** Stands in for the part of Living Seasons that the fridge talks to, by the same names. Only in the tests. */
public class Spoilage implements ModInitializer {
	public static volatile long now;
	public static final int DAY = 24000;
	public static final DataComponentType<Long> SPOILS = Registry.register(BuiltInRegistries.DATA_COMPONENT_TYPE, Identifier.fromNamespaceAndPath("living_seasons", "spoils"),
		DataComponentType.<Long>builder().persistent(Codec.LONG).networkSynchronized(ByteBufCodecs.VAR_LONG).build());

	public static long life(ItemStack s) {
		return 10L * DAY;
	}

	@Override
	public void onInitialize() {
	}
}

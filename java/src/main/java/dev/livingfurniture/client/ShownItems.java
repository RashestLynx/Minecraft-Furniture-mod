package dev.livingfurniture.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import dev.livingfurniture.home.CrateEntity;
import dev.livingfurniture.home.DisplayEntity;
import dev.livingfurniture.home.HandBlock;
import dev.livingfurniture.home.HandEntity;
import dev.livingfurniture.home.Home;
import net.fabricmc.fabric.api.client.rendering.v1.BlockRenderLayerMap;
import net.minecraft.client.renderer.LevelRenderer;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderer;
import net.minecraft.client.renderer.blockentity.BlockEntityRendererProvider;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderers;
import net.minecraft.client.renderer.blockentity.state.BlockEntityRenderState;
import net.minecraft.client.renderer.chunk.ChunkSectionLayer;
import net.minecraft.client.renderer.feature.ModelFeatureRenderer;
import net.minecraft.client.renderer.item.ItemModelResolver;
import net.minecraft.client.renderer.item.ItemStackRenderState;
import net.minecraft.client.renderer.state.CameraRenderState;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.core.Direction;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.Vec3;

import java.util.ArrayList;
import java.util.List;

/** The things on a shelf or a tool rack, and the picture on the front of a crate. */
public class ShownItems<T extends HandEntity> implements BlockEntityRenderer<T, ShownItems.State> {
	private record Shown(ItemStackRenderState item, double x, double y, double z) {
	}

	public static class State extends BlockEntityRenderState {
		private final List<Shown> items = new ArrayList<>();
		private float size, turn;
		private int light;
	}

	private final ItemModelResolver models;

	private ShownItems(BlockEntityRendererProvider.Context context) {
		models = context.itemModelResolver();
	}

	public static void register() {
		BlockEntityRenderers.register(Home.DISPLAY, ShownItems::new);
		BlockEntityRenderers.register(Home.CRATES, ShownItems::new);
		BlockRenderLayerMap.putBlocks(ChunkSectionLayer.CUTOUT, Home.BRASS_CHANDELIER, Home.ANTLER_CHANDELIER, Home.CANDLE_SCONCE, Home.GLASS_LAMP, Home.BRASS_LANTERN, Home.OIL_LAMP, dev.livingfurniture.home.CavePainting.BLOCK, dev.livingfurniture.block.ModBlocks.FIRE_PIT);
		for (var b : dev.livingfurniture.decor.Pieces.ALL) if (b instanceof dev.livingfurniture.decor.PieceBlock p && p.spec.cut) BlockRenderLayerMap.putBlocks(ChunkSectionLayer.CUTOUT, b);
	}

	@Override
	public State createRenderState() {
		return new State();
	}

	@Override
	public void extractRenderState(T of, State to, float partialTick, Vec3 camera, ModelFeatureRenderer.CrumblingOverlay cracks) {
		BlockEntityRenderer.super.extractRenderState(of, to, partialTick, camera, cracks);
		Direction f = of.getBlockState().getValue(HandBlock.FACING), side = f.getCounterClockWise();
		to.items.clear();
		to.turn = 180 - f.toYRot();
		to.light = to.lightCoords;
		if (of instanceof CrateEntity c) {
			to.size = 0.5F;
			// Nothing shines inside the crate: its front is lit by what is before it.
			if (c.getLevel() != null) to.light = LevelRenderer.getLightColor(c.getLevel(), c.getBlockPos().relative(f));
			show(of, to, c.kind, 0.5 + f.getStepX() * 0.51, 0.5, 0.5 + f.getStepZ() * 0.51);
		} else if (of instanceof DisplayEntity d) {
			boolean rack = d.rack();
			double back = rack ? -0.36 : -0.25;
			to.size = rack ? 0.46F : 0.38F;
			for (int i = 0; i < 4; i++) {
				double u = i % 2 == 0 ? -0.24 : 0.24, y = rack ? (i < 2 ? 0.26 : 0.74) : i < 2 ? 0.28 : 0.78;
				show(of, to, d.items.get(i), 0.5 + side.getStepX() * u + f.getStepX() * back, y, 0.5 + side.getStepZ() * u + f.getStepZ() * back);
			}
		}
	}

	private void show(T of, State to, ItemStack s, double x, double y, double z) {
		if (s.isEmpty()) return;
		ItemStackRenderState item = new ItemStackRenderState();
		models.updateForTopItem(item, s, ItemDisplayContext.FIXED, of.getLevel(), null, 0);
		to.items.add(new Shown(item, x, y, z));
	}

	@Override
	public void submit(State at, PoseStack pose, SubmitNodeCollector to, CameraRenderState camera) {
		for (Shown s : at.items) {
			pose.pushPose();
			pose.translate(s.x, s.y, s.z);
			pose.mulPose(Axis.YP.rotationDegrees(at.turn));
			pose.scale(at.size, at.size, at.size);
			s.item.submit(pose, to, at.light, OverlayTexture.NO_OVERLAY, 0);
			pose.popPose();
		}
	}
}

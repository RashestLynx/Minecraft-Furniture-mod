package dev.livingfurniture.decor;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

import java.util.Map;

/** What a decoration does, as written by tools/pieces.py. What is not there is null, zero or false. */
public class Spec {
	public String id, kind, mount, toggle, joins, sound, click, play, color;
	/** Where its blocks are, facing north: to the right of whoever looks from behind, up, and back. */
	public int[][] cells;
	/** For each block: how high one sits there, and how many quarter turns away from the front. Null where nobody sits. */
	public double[][] sits;
	/** For each block: which one has the pillow, or -1. */
	public int[] sleep;
	/** What one can touch of each block, facing north. */
	public double[][] hits;
	public boolean face, on, clock, solid, burn, dye, cut, store;
	public int light, pick, first;
	public float hard;
	private Map<Direction, VoxelShape>[] shapes;

	int size() {
		return cells == null ? 1 : cells.length;
	}

	/** From the first of its blocks to this one. */
	BlockPos offset(int part, Direction f) {
		if (cells == null) return BlockPos.ZERO;
		int x = cells[part][0], y = cells[part][1], z = cells[part][2];
		return switch (f) {
			case EAST -> new BlockPos(-z, y, x);
			case SOUTH -> new BlockPos(-x, y, -z);
			case WEST -> new BlockPos(z, y, -x);
			default -> new BlockPos(x, y, z);
		};
	}

	@SuppressWarnings("unchecked")
	VoxelShape shape(int part, Direction f) {
		if (shapes == null) {
			shapes = new Map[size()];
			for (int i = 0; i < shapes.length; i++) {
				double[] h = hits[i];
				shapes[i] = Shapes.rotateHorizontal(Shapes.create(new AABB(h[0] / 16, h[1] / 16, h[2] / 16, h[3] / 16, h[4] / 16, h[5] / 16)));
			}
		}
		return shapes[part].get(f);
	}
}

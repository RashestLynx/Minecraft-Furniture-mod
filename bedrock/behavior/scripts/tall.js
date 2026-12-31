/** Floor lamps and parasols are two blocks tall. */
const TOP = "lf:top";

export const up = (block, dy) => {
  try {
    return block.offset({ x: 0, y: dy, z: 0 });
  } catch (e) {
    return undefined;
  }
};
/** The other half of a lamp or a parasol, seen from where one half is or was. */
export function other(block, id = block.typeId) {
  const above = up(block, 1), below = up(block, -1);
  if (above?.typeId === id && above.permutation.getState(TOP)) return above;
  return below?.typeId === id && !below.permutation.getState(TOP) ? below : undefined;
}

export function register(registry) {
  registry.registerCustomComponent("lf:tall", {
    beforeOnPlayerPlace(e) {
      const above = up(e.block, 1);
      if (!above?.isAir && above?.typeId !== "lf:glow") e.cancel = true;
    },
    onPlace({ block }) {
      if (!block.permutation.getState(TOP)) up(block, 1)?.setPermutation(block.permutation.withState(TOP, true));
    },
    onBreak({ block, brokenBlockPermutation }) {
      other(block, brokenBlockPermutation.type.id)?.setType("minecraft:air");
    },
  });
  // A click folds a parasol up or opens it.
  registry.registerCustomComponent("lf:parasol", {
    onPlayerInteract({ block, dimension }) {
      const open = !block.permutation.getState("lf:open");
      for (const b of [block, other(block)]) b?.setPermutation(b.permutation.withState("lf:open", open));
      dimension.playSound("dig.cloth", block.center(), { volume: 0.7, pitch: open ? 1.1 : 0.9 });
    },
  });
}

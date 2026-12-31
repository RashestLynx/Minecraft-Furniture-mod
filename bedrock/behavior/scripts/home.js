import { world, system, BlockPermutation, BlockTypes } from "@minecraft/server";

/**
 * The shelf, the tool rack and the crate. A block of our own cannot hold anything on Bedrock, so an unseen helper stands
 * in each one that does, with the things themselves, and others show what is in it. People touch the block, not the
 * helpers. The lights that came with them are here too. All of it comes from the Stone Age Mod and keeps its names.
 */
const SHELF = "flintfall:shelf", RACK = "flintfall:tool_rack", CRATE = "flintfall:crate", STORE = "lf:home_store", SHOW = "flintfall:show";
const OF = "flintfall:of", ITEM = "flintfall:item", STACKS = 32;
const HOLDS = new Set([SHELF, RACK, CRATE]);
const DIR = { north: [0, -1], south: [0, 1], west: [-1, 0], east: [1, 0] }, YAW = { south: 0, west: 90, north: 180, east: 270 };
const facing = (b) => b.permutation.getState("minecraft:cardinal_direction") ?? "north";

const inside = (e) => e?.getComponent("minecraft:inventory")?.container;
const held = (p) => inside(p)?.getItem(p.selectedSlotIndex);
const say = (p, text) => p.onScreenDisplay.setActionBar(text);

/** Takes some of what is held; creative hands never run out. */
function use(p, n) {
  const s = held(p);
  if (!s || p.getGameMode() === "Creative") return;
  if (s.amount <= n) return inside(p).setItem(p.selectedSlotIndex, undefined);
  s.amount -= n;
  inside(p).setItem(p.selectedSlotIndex, s);
}
function give(p, s) {
  const over = inside(p)?.addItem(s);
  if (over) p.dimension.spawnItem(over, p.location);
}
const all = (c) => Array.from({ length: c.size }, (_, i) => c.getItem(i));

// ---------------------------------------------------------------- the helpers

const middle = ({ x, y, z }) => ({ x: x + 0.5, y: y + 0.5, z: z + 0.5 });
const keyOf = ({ x, y, z }) => `${x},${y},${z}`;
const footOf = ({ location: { x, y, z } }) => ({ x: Math.floor(x), y: Math.floor(y), z: Math.floor(z) });
const storeOf = (dim, p) => dim.getEntities({ type: STORE, location: middle(p), maxDistance: 0.4 })[0];
const shownAt = (dim, p) => dim.getEntities({ type: SHOW, location: middle(p), maxDistance: 2 }).filter((e) => e.getDynamicProperty(OF) === keyOf(p));
const at = (dim, p) => {
  try {
    return dim.getBlock(p);
  } catch (e) {
    return undefined;
  }
};

/** The game holds blocks, flat items and tools at angles of their own. The model turns each to the front; `off` is how far it then sits from its point, to the right and up, at full size. */
const BLOCK = 0, FLAT = 1, TOOL = 2, OFF = [[-0.1, -0.34], [-0.07, 0.2], [0.33, 0.35]], BOW = [-0.05, 0.09];
const TOOLS = /(_sword|_pickaxe|_axe|_shovel|_hoe|_spear|:bow|:trident|:mace|:stick|:bone|_rod|_on_a_stick)$/;
/** Blocks that are a flat picture in the hand. */
const FLAT_BLOCKS = /^(lf:(.*_couch|.*_parasol|floor_lamp|fridge|freezer)|ls:(fridge|freezer)|flintfall:brass_lantern)$|^minecraft:.*(torch|lantern|flower_pot|sapling|door|bed|brewing_stand|cauldron|hopper|campfire|chain|ladder|rail|pane|bars|vine|vines|waterlily|flower|tulip|orchid|allium|azure_bluet|daisy|dandelion|poppy|lily_of_the_valley|rose|bush|lilac|peony|short_grass|tall_grass|fern|propagule|mushroom|fungus|roots|sprouts|coral|coral_fan|candle|sign|banner|cake|kelp|seagrass|sugar_cane|reeds|repeater|comparator|bell|wart|frame|lever|tripwire_hook|web|wheat|beetroot|pointed_dripstone|dripleaf|sea_pickle|turtle_egg|bamboo|amethyst_cluster|amethyst_bud|lichen|wire|string|petals|litter|eyeblossom|cocoa)$/;
const poseOf = (id) => (TOOLS.test(id) ? TOOL : id === "minecraft:crossbow" ? BLOCK : BlockTypes.get(id) && (/trapdoor$/.test(id) || !FLAT_BLOCKS.test(id)) ? BLOCK : FLAT);
/** One thing to show: `right` and `up` as seen from the front, `out` toward whoever looks. */
function thing(b, id, right, up, out, size) {
  const way = facing(b), [fx, fz] = DIR[way], pose = poseOf(id), [r, u] = id === "minecraft:bow" ? BOW : OFF[pose], side = right - r * size;
  return { item: id, x: b.x + 0.5 + fz * side + fx * out, y: b.y + up - u * size, z: b.z + 0.5 - fx * side + fz * out, size, pose, yaw: YAW[way] };
}
/** What is to be seen in it, and where. */
function wanted(b, items) {
  if (b.typeId === CRATE) return items.filter(Boolean).slice(0, 1).map((s) => thing(b, s.typeId, 0, 0.5, 0.53, 0.5));
  const rack = b.typeId === RACK;
  return items.slice(0, 4).flatMap((s, i) => (s ? [thing(b, s.typeId, i % 2 ? 0.24 : -0.24, (rack ? 0.26 : 0.28) + (i < 2 ? 0 : rack ? 0.48 : 0.5), rack ? -0.36 : -0.25, rack ? 0.46 : 0.38)] : []));
}
function draw(b, store) {
  const dim = b.dimension, want = store ? wanted(b, all(inside(store))) : [], have = shownAt(dim, b);
  while (have.length > want.length) have.pop().remove();
  want.forEach((w, i) => {
    const e = have[i] ?? dim.spawnEntity(SHOW, { x: w.x, y: w.y, z: w.z });
    e.setDynamicProperty(OF, keyOf(b));
    if (have[i]) e.teleport({ x: w.x, y: w.y, z: w.z });
    e.setRotation({ x: 0, y: w.yaw });
    e.setProperty("flintfall:size", w.size);
    e.setProperty("flintfall:flat", w.pose);
    if (e.getDynamicProperty(ITEM) === w.item) return;
    e.setDynamicProperty(ITEM, w.item);
    e.runCommand(`replaceitem entity @s slot.weapon.mainhand 0 ${w.item}`);
  });
}
/** The block is no longer there: what was in it falls out. */
function gone(dim, p, store) {
  for (const e of shownAt(dim, p)) e.remove();
  if (!store) return;
  const items = all(inside(store)).filter(Boolean);
  inside(store).clearAll();
  store.remove();
  for (const s of items) dim.spawnItem(s, { x: p.x + 0.5, y: p.y + 0.6, z: p.z + 0.5 });
}

// ---------------------------------------------------------------- clicks

function onDisplay(b, p, hit) {
  const dim = b.dimension, rack = b.typeId === RACK, h = held(p), [fx, fz] = DIR[facing(b)];
  // Left and right, below and above, seen from the front.
  const i = ((hit.x - 0.5) * fz - (hit.z - 0.5) * fx > 0 ? 1 : 0) + (hit.y > 0.5 ? 2 : 0);
  let store = storeOf(dim, b);
  const was = store && inside(store).getItem(i);
  if (was) {
    inside(store).setItem(i, undefined);
    give(p, was);
  } else if (!h) return;
  else if (rack && !h.getComponent("minecraft:durability")) return say(p, "Only tools and weapons fit here");
  else {
    store ??= dim.spawnEntity(STORE, middle(b));
    const n = rack ? 1 : h.amount;
    inside(store).setItem(i, h);
    use(p, n);
  }
  dim.playSound("block.itemframe.add_item", middle(b), { volume: 0.7 });
  draw(b, store);
}

/** Whether both may lie in one crate. What does not stack is still counted by its kind. */
const alike = (a, b) => a.isStackableWith(b) || (a.maxAmount === 1 && a.typeId === b.typeId);

/** What is held goes in. An empty hand takes a stack out, or a single one when sneaking. */
function onCrate(b, p) {
  const dim = b.dimension, h = held(p);
  let store = storeOf(dim, b), items = store ? all(inside(store)) : [], kind = items.find(Boolean);
  if (h && (!kind || alike(kind, h)) && !/shulker_box$/.test(h.typeId)) {
    store ??= dim.spawnEntity(STORE, middle(b));
    const over = inside(store).addItem(h);
    use(p, h.amount - (over?.amount ?? 0));
  } else if (!h && kind) {
    const last = items.findLastIndex(Boolean), s = items[last], n = p.isSneaking ? 1 : s.amount;
    if (s.amount > n) {
      const rest = s.clone();
      rest.amount -= n;
      inside(store).setItem(last, rest);
      s.amount = n;
    } else inside(store).setItem(last, undefined);
    give(p, s);
  }
  dim.playSound("hit.wood", middle(b), { volume: 0.7, pitch: 1.2 });
  draw(b, store);
  items = store ? all(inside(store)).filter(Boolean) : [];
  kind = items[0];
  if (!kind) return say(p, "Empty: holds 32 stacks of one item");
  say(p, { rawtext: [kind.nameTag ? { text: kind.nameTag } : { translate: kind.localizationKey }, { text: `: ${items.reduce((n, s) => n + s.amount, 0)}/${kind.maxAmount * STACKS}` }] });
}

/** Whether a click was for one of these. Sneaking with something in the hand builds against it, as with a chest. */
export function clicked({ player, block, itemStack, faceLocation, isFirstEvent }) {
  if (!HOLDS.has(block.typeId) || (player.isSneaking && itemStack)) return false;
  if (isFirstEvent !== false) touch(player, block, faceLocation);
  return true;
}
/** Not now: the game does not let us change anything while it still asks. */
function touch(player, block, faceLocation) {
  // The game tells the height of a click on a side upside down (measured in 1.26.71, all four sides). Not every click says
  // where it hit; then it is where the player looks, and that height is right.
  const dim = block.dimension, pos = { x: block.x, y: block.y, z: block.z }, f = faceLocation;
  const hit = f ? { x: f.x, y: 1 - f.y, z: f.z } : player.getBlockFromViewDirection?.({ maxDistance: 8 })?.faceLocation ?? { x: 0.5, y: 0.5, z: 0.5 };
  system.run(() => {
    const b = player.isValid && at(dim, pos);
    if (b && HOLDS.has(b.typeId)) b.typeId === CRATE ? onCrate(b, player) : onDisplay(b, player, hit);
  });
}

// ---------------------------------------------------------------- lights

const LIGHT = /^flintfall:(brass_chandelier|antler_chandelier|candle_sconce|glass_lamp)$/;
/** What a light hangs from or stands on. */
function hangs(b) {
  const [fx, fz] = DIR[facing(b)], to = /chandelier/.test(b.typeId) ? [0, 1, 0] : /sconce/.test(b.typeId) ? [-fx, 0, -fz] : [0, -1, 0];
  try {
    const o = b.offset({ x: to[0], y: to[1], z: to[2] });
    return !o || !(o.isAir || o.isLiquid || o.typeId === "lf:glow");
  } catch (e) {
    return true;
  }
}
// ---------------------------------------------------------------- cave paintings

const PAINTING = "ls:cave_painting", PAINT = "ls:cave_paint", SIDE = "ls:side", DESIGN = "ls:design", DESIGNS = 8;
const OUT = { North: [0, -1], East: [1, 0], South: [0, 1], West: [-1, 0] }, FACES = Object.keys(OUT);
/** What cannot be painted on: anything that is no whole wall, as far as names tell. */
const NO_WALL = /^(lf|ls|flintfall):|(sapling|flower|tulip|grass|fern|vine|mushroom|torch|lantern|ladder|sign|banner|button|lever|rail|carpet|fence|wall|door|pane|chain|bars|candle|coral|coral_fan|bush|bed|head|skull|layer|web|plate|chest|slab|stairs)$/;

/** Paints on a wall. Used on a painting it paints the next one over it. */
function paint(p, block, face) {
  if (block.typeId === PAINTING) block.setPermutation(block.permutation.withState(DESIGN, (block.permutation.getState(DESIGN) + 1) % DESIGNS));
  else {
    const to = OUT[face], on = to && at(block.dimension, { x: block.x + to[0], y: block.y, z: block.z + to[1] });
    if (!on || !(on.isAir || on.typeId === "lf:glow") || block.isAir || block.isLiquid || NO_WALL.test(block.typeId)) return;
    on.setPermutation(BlockPermutation.resolve(PAINTING, { [SIDE]: FACES.indexOf(face), [DESIGN]: Math.floor(Math.random() * DESIGNS) }));
  }
  block.dimension.playSound("brush.generic", middle(block), { pitch: 0.9 });
  if (p.getGameMode() === "Creative") return;
  const s = held(p), worn = s?.typeId === PAINT && s.getComponent("minecraft:durability");
  if (!worn) return;
  if (worn.damage + 1 >= worn.maxDurability) {
    inside(p).setItem(p.selectedSlotIndex, undefined);
    p.dimension.playSound("random.break", p.location);
  } else {
    worn.damage++;
    inside(p).setItem(p.selectedSlotIndex, s);
  }
}
/** It goes with the wall. */
function flake(b) {
  const [dx, dz] = OUT[FACES[b.permutation.getState(SIDE)]], wall = at(b.dimension, { x: b.x - dx, y: b.y, z: b.z - dz });
  if (wall && (wall.isAir || wall.isLiquid)) b.setType("minecraft:air");
}

const check = (b) => b?.typeId === PAINTING ? flake(b) : LIGHT.test(b?.typeId) && !hangs(b) && b.dimension.runCommand(`setblock ${b.x} ${b.y} ${b.z} air destroy`);

// ---------------------------------------------------------------- the world around it

export function register(registry, items) {
  registry.registerCustomComponent("flintfall:thing", {});
  // Tells the game that these can be used, also with an empty hand. A click that was already dealt with does not get here.
  registry.registerCustomComponent("lf:holds", { onPlayerInteract: ({ player, block, faceLocation }) => player && touch(player, block, faceLocation) });
  registry.registerCustomComponent("lf:painting", { onTick: ({ block }) => flake(block) });
  items.registerCustomComponent("lf:paints", { onUseOn: ({ source, block, blockFace }) => source?.typeId === "minecraft:player" && paint(source, block, blockFace) });
}
export function placed(block) {
  if (block.isValid !== false) check(block);
}
export function broken(block, perm) {
  if (HOLDS.has(perm.type.id)) gone(block.dimension, block, storeOf(block.dimension, block));
  for (const [x, y, z] of [[0, 1, 0], [0, -1, 0], [1, 0, 0], [-1, 0, 0], [0, 0, 1], [0, 0, -1]]) try {
    check(block.offset({ x, y, z }));
  } catch (e) {}
}
/** Now and then: one that a creeper or a command took away drops what it held. */
export function tick() {
  if (system.currentTick % 20) return;
  for (const id of new Set(world.getAllPlayers().map((p) => p.dimension.id))) {
    const dim = world.getDimension(id);
    for (const e of dim.getEntities({ type: STORE })) {
      const p = footOf(e), b = at(dim, p);
      if (b && !HOLDS.has(b.typeId)) gone(dim, p, e);
    }
    for (const e of dim.getEntities({ type: SHOW })) {
      const [x, y, z] = (e.getDynamicProperty(OF) ?? "").split(",").map(Number), b = Number.isFinite(z) ? at(dim, { x, y, z }) : undefined;
      if (b && !HOLDS.has(b.typeId)) e.remove();
    }
  }
}

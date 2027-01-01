import { world, system, BlockPermutation, ItemStack } from "@minecraft/server";
import { KINDS } from "./pieces_data.js";
import { sit } from "./seats.js";
import { lieDown } from "./sleep.js";

/** All decorations: pieces of several blocks, what a click does, and how they join. What each one does is in pieces_data.js. */
const FACING = "minecraft:cardinal_direction", AROUND = ["north", "east", "south", "west"];
const SIDES = { north: [0, -1], east: [1, 0], south: [0, 1], west: [-1, 0] };
const OF = new Map();
for (const [kind, k] of Object.entries(KINDS)) for (const id of k.ids) OF.set(`lf:${id}`, { ...k, kind });
export const pieceOf = (id) => OF.get(id);
const turn = (f, by) => AROUND[(AROUND.indexOf(f) + by + 4) % 4];
const facing = (perm) => perm.getState(FACING) ?? "north";
const part = (perm) => perm.getState("lf:part") ?? 0;

const near = (block, x, y, z) => {
  try {
    return block.offset({ x, y, z });
  } catch (e) {
    return undefined;
  }
};
const beside = (block, side) => near(block, SIDES[side][0], 0, SIDES[side][1]);
const empty = (b) => b?.isAir || b?.typeId === "lf:glow";

/** From the first block of a piece to one of the others. */
function offset([x, y, z], f) {
  return f === "east" ? [-z, y, x] : f === "south" ? [-x, y, -z] : f === "west" ? [z, y, -x] : [x, y, z];
}
/** Where the blocks are of the piece that has this block at this place, the first one first. */
export function cellsOf({ x, y, z }, perm) {
  const k = OF.get(perm.type.id);
  if (!k?.cells) return [{ x, y, z }];
  const f = facing(perm), [ox, oy, oz] = offset(k.cells[part(perm)], f);
  return k.cells.map((c) => {
    const [dx, dy, dz] = offset(c, f);
    return { x: x + dx - ox, y: y + dy - oy, z: z + dz - oz };
  });
}
/** Each block of the piece that this one belongs, or belonged, to: [block, which]. */
export function blocksOf(block, perm = block.permutation) {
  return cellsOf(block, perm).map((p, i) => [near(block, p.x - block.x, p.y - block.y, p.z - block.z), i]);
}
const whole = (block, perm) => blocksOf(block, perm).filter(([b, i]) => b?.typeId === perm.type.id && part(b.permutation) === i && facing(b.permutation) === facing(perm)).map(([b]) => b);

/** Whether what it hangs on or stands on is there. What is not loaded counts as there. */
function held(block, k, perm) {
  if (!k.mount || part(perm)) return true;
  const o = k.mount === "wall" ? beside(block, turn(facing(perm), 2)) : near(block, 0, k.mount === "ceiling" ? 1 : -1, 0);
  return !o || !(empty(o) || o.isLiquid);
}

const goesOn = (block, k, perm, n) => n && OF.get(n.typeId)?.kind === k.kind && facing(n.permutation) === facing(perm) && part(n.permutation) === part(perm);
function shape(block) {
  const k = OF.get(block?.typeId);
  if (!k?.joins) return;
  let perm = block.permutation, changed = false;
  const f = facing(perm), want = k.joins === "flat" ? Object.fromEntries(AROUND.map((s) => [s, beside(block, s)?.typeId === block.typeId]))
    : { left: !!goesOn(block, k, perm, beside(block, turn(f, -1))), right: !!goesOn(block, k, perm, beside(block, turn(f, 1))), ...(k.joins === "sheet" ? { up: !!goesOn(block, k, perm, near(block, 0, 1, 0)) } : {}) };
  for (const [s, v] of Object.entries(want)) if (perm.getState(`lf:${s}`) !== v) {
    perm = perm.withState(`lf:${s}`, v);
    changed = true;
  }
  if (changed) block.setPermutation(perm);
}
function around(block) {
  for (const s of AROUND) shape(beside(block, s));
  shape(near(block, 0, -1, 0));
  shape(near(block, 0, 1, 0));
}

/** All blocks that open or light up together with this one. */
function together(block, k) {
  const all = new Map(), next = [block], f = facing(block.permutation);
  while (next.length && all.size < 256) {
    const b = next.shift(), key = b && `${b.x},${b.y},${b.z}`;
    if (!b || all.has(key) || OF.get(b.typeId)?.kind !== k.kind || facing(b.permutation) !== f) continue;
    all.set(key, b);
    if (k.cells) next.push(...whole(b, b.permutation));
    if (k.joins === "row" || k.joins === "sheet") next.push(beside(b, turn(f, 1)), beside(b, turn(f, -1)));
    if (k.joins === "sheet") next.push(near(b, 0, 1, 0), near(b, 0, -1, 0));
  }
  return [...all.values()];
}

/** The day begins at six in the morning. */
const now = () => (world.getTimeOfDay() + 6000) % 24000;
const hour = () => Math.floor(now() / 1000) % 12;
function tellTime(player) {
  const t = now(), h = Math.floor(t / 1000), m = Math.floor(((t % 1000) * 60) / 1000);
  player.onScreenDisplay.setActionBar(`${h % 12 || 12}:${String(m).padStart(2, "0")} ${h < 12 ? "AM" : "PM"}`);
}

function dyed(block, k, player) {
  const s = player.getComponent("minecraft:equippable")?.getEquipment("Mainhand"), c = s?.typeId.match(/^minecraft:(.+)_dye$/)?.[1], id = `lf:${c}_${k.kind}`;
  if (!c || !OF.has(id)) return false;
  if (id === block.typeId) return true;
  for (const b of whole(block, block.permutation)) b.setPermutation(BlockPermutation.resolve(id, b.permutation.getAllStates()));
  shape(block);
  around(block);
  block.dimension.playSound("dig.cloth", block.center());
  if (player.getGameMode() === "Creative") return true;
  const slot = player.getComponent("minecraft:equippable").getEquipmentSlot("Mainhand");
  if (slot.amount > 1) slot.amount--;
  else slot.setItem(undefined);
  return true;
}

// ---------------------------------------------------------------- the pieces that do more than open or light up

const WHITE_KEYS = [0, 2, 4, 5, 7, 9, 11], RECORDS = ["cat", "blocks", "chirp", "far", "mall"];
const SNACKS = ["cookie", "apple", "baked_potato", "pumpkin_pie", "dried_kelp", "honey_bottle", "sweet_berries", "golden_carrot"];
const STATIONS = [["cat", "C418 - Cat"], ["blocks", "C418 - Blocks"], ["stal", "C418 - Stal"], ["mellohi", "C418 - Mellohi"], ["otherside", "Lena Raine - otherside"]];
const any = (list) => list[Math.floor(Math.random() * list.length)];
const PLAYS = {
  /** The note under the finger: two octaves, the low ones to the left of whoever sits there. */
  piano({ block, at }) {
    const f = facing(block.permutation), hit = at ?? { x: 0.5, z: 0.5 }, x = { north: hit.x, east: hit.z, south: 1 - hit.x, west: 1 - hit.z }[f] + part(block.permutation);
    const key = Math.max(0, Math.min(13, Math.floor((30 - x * 16) / 2))), note = WHITE_KEYS[key % 7] + (key > 6 ? 12 : 0);
    block.dimension.playSound("note.harp", block.center(), { volume: 1, pitch: 2 ** ((note - 12) / 12) });
  },
  dart({ block, player }) {
    const n = 1 + Math.floor(Math.random() * 20), luck = Math.floor(Math.random() * 20);
    player.onScreenDisplay.setActionBar(luck === 0 ? "Bullseye! 50 points" : luck < 3 ? `Triple ${n}! ${n * 3} points` : luck < 6 ? `Double ${n}! ${n * 2} points` : luck > 17 ? "You missed the board" : n === 1 ? "1 point" : `${n} points`);
    block.dimension.playSound("random.bowhit", block.center(), { volume: 0.7, pitch: luck === 0 ? 1.6 : 1.2 });
  },
  vend({ block, player }) {
    const s = player.getComponent("minecraft:equippable")?.getEquipment("Mainhand");
    if (s?.typeId !== "minecraft:emerald") return player.onScreenDisplay.setActionBar("A snack costs one emerald");
    if (player.getGameMode() !== "Creative") {
      const slot = player.getComponent("minecraft:equippable").getEquipmentSlot("Mainhand");
      if (slot.amount > 1) slot.amount--;
      else slot.setItem(undefined);
    }
    const [dx, dz] = SIDES[facing(block.permutation)], p = cellsOf(block, block.permutation)[0];
    block.dimension.spawnItem(new ItemStack(`minecraft:${any(SNACKS)}`, 1), { x: p.x + 0.5 + dx * 0.75, y: p.y + 0.3, z: p.z + 0.5 + dz * 0.75 });
    block.dimension.playSound("random.click", block.center(), { volume: 0.7, pitch: 1.2 });
  },
};
const quiet = (block, songs) => songs.forEach((r) => block.dimension.runCommand(`execute positioned ${block.x} ${block.y} ${block.z} run stopsound @a[r=80] record.${r}`));
/** Station 1 to 5, or 0 for off. */
function radio(block, n, player) {
  quiet(block, STATIONS.map(([id]) => id));
  if (n) block.dimension.playSound(`record.${STATIONS[n - 1][0]}`, block.center(), { volume: 1 });
  player?.onScreenDisplay.setActionBar(n ? `Now playing: ${STATIONS[n - 1][1]}` : "Radio off");
}
function record(block, on) {
  quiet(block, RECORDS);
  if (on) block.dimension.playSound(`record.${any(RECORDS)}`, block.center(), { volume: 1 });
}

/** Sits down on this block of a piece, or on the seat below it. Whether there is one. */
function seated(block, k, player) {
  const perm = block.permutation, me = part(perm), under = k.cells ? k.cells.findIndex((c, i) => k.sits[i] && c[0] === k.cells[me][0] && c[2] === k.cells[me][2]) : 0;
  const i = k.sits[me] ? me : under;
  if (!k.sits[i]) return false;
  const on = blocksOf(block)[i][0];
  if (on) sit(on, player, k.sits[i][0], turn(facing(perm), k.sits[i][1]));
  return true;
}

export function register(registry) {
  registry.registerCustomComponent("lf:piece", {
    beforeOnPlayerPlace(e) {
      const k = OF.get(e.permutationToPlace.type.id), side = e.face?.toLowerCase();
      if (k.mount === "wall" && side in SIDES) e.permutationToPlace = e.permutationToPlace.withState(FACING, side);
      if (k.clock) e.permutationToPlace = e.permutationToPlace.withState("lf:pick", hour());
      if (!held(e.block, k, e.permutationToPlace) || blocksOf(e.block, e.permutationToPlace).some(([b, i]) => i && !empty(b))) e.cancel = true;
    },
    onPlace({ block }) {
      const perm = block.permutation;
      if (OF.get(block.typeId)?.cells && !part(perm)) for (const [b, i] of blocksOf(block)) if (i && empty(b)) b.setPermutation(perm.withState("lf:part", i));
      shape(block);
      around(block);
    },
    onBreak({ block, brokenBlockPermutation: perm }) {
      if (OF.get(perm.type.id)?.play === "record") record(block, false);
      if (OF.get(perm.type.id)?.play === "radio" && perm.getState("lf:pick")) radio(block, 0);
      if (OF.get(perm.type.id)?.cells) for (const b of whole(block, perm)) b.setType("minecraft:air");
      around(block);
    },
    onPlayerInteract({ block, player, dimension, faceLocation }) {
      const k = OF.get(block.typeId);
      if (!player || !k || (k.dye && dyed(block, k, player)) || k.store) return;
      // Sneaking works the bubbles of a hot tub and the like; otherwise one sits down.
      if (k.sits && !(player.isSneaking && k.toggle)) return void seated(block, k, player);
      if (k.sleep) return lieDown(player, blocksOf(block)[k.sleep[part(block.permutation)]][0], turn(facing(block.permutation), 2));
      if (k.clock) return tellTime(player);
      if (PLAYS[k.play]) return PLAYS[k.play]({ block, player, at: faceLocation });
      const s = k.toggle ? `lf:${k.toggle}` : k.pick && "lf:pick";
      if (!s) return;
      const was = block.permutation.getState(s), to = k.toggle ? !was : (was + 1) % k.pick;
      for (const b of together(block, k)) b.setPermutation(b.permutation.withState(s, to));
      if (k.play === "record") record(block, to);
      if (k.play === "radio") radio(block, to, player);
      dimension.playSound(k.click ?? "random.click", block.center(), { volume: 0.6, pitch: k.toggle ? (to ? 1.1 : 0.9) : 1 });
    },
  });
  // On its own: the game wants a timer on every block that has something to do now and then.
  registry.registerCustomComponent("lf:clock", {
    onTick({ block }) {
      if (OF.get(block.typeId)?.clock && block.permutation.getState("lf:pick") !== hour()) block.setPermutation(block.permutation.withState("lf:pick", hour()));
    },
  });
}

/** Somebody took a block away: what hung on it or stood on it falls. */
export function broken(block) {
  for (const n of [near(block, 0, 1, 0), near(block, 0, -1, 0), ...AROUND.map((s) => beside(block, s))]) {
    const k = OF.get(n?.typeId);
    if (k?.mount && !held(n, k, n.permutation)) n.dimension.runCommand(`setblock ${n.x} ${n.y} ${n.z} air destroy`);
  }
}

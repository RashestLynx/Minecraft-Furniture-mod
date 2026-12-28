import { ItemStack } from "@minecraft/server";
import { MEALS } from "./meals.js";

/**
 * The stove cooks what lies in it, while nobody has it open: dishes first, then whatever is raw. Mods cannot make a
 * furnace on Bedrock, so this looks once a second and does it by hand.
 */
const LIT = "lf:lit";
export const HEAT = "lf:heat";
/** Looks until something is done: five seconds, twice as fast as a furnace. */
const DONE = 5;
const RAW = { "minecraft:potato": "minecraft:baked_potato", "minecraft:kelp": "minecraft:dried_kelp", "deermod:venison": "deermod:cooked_venison" };
for (const n of ["beef", "porkchop", "chicken", "mutton", "rabbit", "cod", "salmon"]) RAW[`minecraft:${n}`] = `minecraft:cooked_${n}`;
/** How many things one piece of these cooks. */
const FUEL = { "minecraft:coal": 8, "minecraft:charcoal": 8, "minecraft:coal_block": 80, "minecraft:blaze_rod": 12, "minecraft:dried_kelp_block": 20 };
const LOGS = new Proxy(FUEL, { get: (all, id) => all[id] ?? (/_(log|wood)$/.test(id) ? 2 : 0) });
/** How far each stove is with what it cooks. */
const far = new Map();

/** How much of which slot goes into it, if there is enough of everything. */
export function gather(items, needs) {
  const take = new Map();
  const all = needs.every(([ids, count]) => {
    let left = count;
    for (const [i, s] of items) {
      if (left <= 0) break;
      if (!ids.includes(s.typeId)) continue;
      const n = Math.min(left, s.amount - (take.get(i) ?? 0));
      if (n > 0) take.set(i, (take.get(i) ?? 0) + n);
      left -= n;
    }
    return left <= 0;
  });
  return all ? take : undefined;
}

function* meals(items) {
  for (const [out, needs] of MEALS) {
    const take = gather(items, needs);
    if (take) yield { out, count: 1, take };
  }
  for (const [i, s] of items) if (RAW[s.typeId]) yield { out: RAW[s.typeId], count: 1, take: new Map([[i, 1]]) };
}

/** What can be made, best first, and which fires will do for it: how many things each still cooks is kept under that name. */
const STOVE = { jobs: meals, fires: () => [[HEAT, LOGS]] };

/** Where it goes: onto a fresh stack of its kind, or into a slot that is empty once what goes in is gone. */
function place(c, items, { out, count, take }) {
  for (const [i, s] of items) if (s.typeId === out && s.amount + count <= 64 && !s.getLore().length) return i;
  for (let i = 0; i < c.size; i++) if (!items.has(i) || items.get(i).amount === take.get(i)) return i;
  return -1;
}

function less(c, i, s, n) {
  if (s.amount <= n) return c.setItem(i, undefined);
  s.amount -= n;
  c.setItem(i, s);
}

/** A fire that burns or can be lit for this, and the slot of the fuel. Nothing the job itself needs is burnt. */
function fireFor(store, items, j, how) {
  for (const [name, fuels] of how.fires(j)) {
    if ((store.getDynamicProperty(name) ?? 0) > 0) return { name };
    for (const [i, s] of items) if (fuels[s.typeId] && s.amount > (j.take.get(i) ?? 0)) return { name, i, n: fuels[s.typeId] };
  }
}

// For whoever works at it: what a stove would cook, whether it has a fire for that, and what to bring from a chest.
const stacks = (c) => {
  const items = new Map();
  for (let i = 0; c && i < c.size; i++) {
    const s = c.getItem(i);
    if (s) items.set(i, s);
  }
  return items;
};
export const fuelOf = (id) => LOGS[id];
export const cooks = (c) => !meals(stacks(c)).next().done;
export const burns = (store) => (store.getDynamicProperty(HEAT) ?? 0) > 0 || [...stacks(store.getComponent("minecraft:inventory")?.container).values()].some((s) => LOGS[s.typeId]);
/** A dish up to four times, or up to 16 of something raw: how many of what. */
export function shopping(c) {
  const items = stacks(c), list = new Map();
  for (const [, needs] of MEALS) {
    for (let times = 4; times > 0; times--) {
      const take = gather(items, needs.map(([ids, n]) => [ids, n * times]));
      if (!take) continue;
      for (const [i, n] of take) list.set(items.get(i).typeId, (list.get(items.get(i).typeId) ?? 0) + n);
      return list;
    }
  }
  for (const s of items.values()) if (RAW[s.typeId]) return list.set(s.typeId, Math.min(16, s.amount));
  return list;
}

/** Once a second, for every stove or furnace that is shut. */
export function cook(block, store, how = STOVE) {
  const c = store?.getComponent("minecraft:inventory")?.container, items = new Map();
  for (let i = 0; c && i < c.size; i++) {
    const s = c.getItem(i);
    if (s) items.set(i, s);
  }
  let j, fire;
  if (items.size) for (const one of how.jobs(items, store)) {
    if (place(c, items, one) < 0 || !(fire = fireFor(store, items, one, how))) continue;
    j = one;
    break;
  }
  if (block.permutation.getState(LIT) !== !!j) block.setPermutation(block.permutation.withState(LIT, !!j));
  if (!j) return void (store && far.delete(store.id));
  if (fire.n) {
    const s = items.get(fire.i), lava = s.typeId === "minecraft:lava_bucket";
    less(c, fire.i, s, 1);
    if (lava) c.setItem(fire.i, new ItemStack("minecraft:bucket"));
    store.setDynamicProperty(fire.name, fire.n);
  }
  const n = (far.get(store.id) ?? 0) + 1;
  if (n < DONE) return void far.set(store.id, n);
  far.delete(store.id);
  store.setDynamicProperty(fire.name, store.getDynamicProperty(fire.name) - 1);
  const to = place(c, items, j);
  for (const [i, k] of j.take) less(c, i, c.getItem(i), k);
  const there = c.getItem(to);
  c.setItem(to, new ItemStack(j.out, there ? there.amount + j.count : j.count));
  how.done?.(j, c, block, store);
  block.dimension.playSound("random.fizz", block.center(), { volume: 0.2, pitch: 1.8 });
}

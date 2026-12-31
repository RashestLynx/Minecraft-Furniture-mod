// Plays the add-on's scripts against a small pretend world: node bedrock/test/simulate.mjs
// It checks our own logic. It cannot tell whether Minecraft itself agrees.
import { cpSync, mkdtempSync, mkdirSync, writeFileSync, readFileSync, readdirSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const pack = fileURLToPath(new URL("../behavior/", import.meta.url));
const dir = mkdtempSync(join(tmpdir(), "lf-"));
process.on("exit", () => rmSync(dir, { recursive: true, force: true }));
cpSync(join(pack, "scripts"), join(dir, "scripts"), { recursive: true });
writeFileSync(join(dir, "package.json"), '{"type":"module"}');
mkdirSync(join(dir, "node_modules/@minecraft/server"), { recursive: true });
writeFileSync(join(dir, "node_modules/@minecraft/server/package.json"), '{"type":"module","exports":"./index.js"}');
writeFileSync(join(dir, "node_modules/@minecraft/server/index.js"), "export const { world, system, ItemStack, BlockPermutation, BlockTypes } = globalThis.mc;");
mkdirSync(join(dir, "node_modules/@minecraft/server-ui"), { recursive: true });
writeFileSync(join(dir, "node_modules/@minecraft/server-ui/package.json"), '{"type":"module","exports":"./index.js"}');
writeFileSync(join(dir, "node_modules/@minecraft/server-ui/index.js"), "export class ActionFormData {}");

// ---------------------------------------------------------------- the pretend world
const list = (d) => readdirSync(join(pack, d), { recursive: true }).filter((f) => f.endsWith(".json"));
const blocks = Object.fromEntries(list("blocks").map((f) => JSON.parse(readFileSync(join(pack, "blocks", f)))["minecraft:block"]).map((b) => [b.description.identifier, b]));
const entities = Object.fromEntries(list("entities").map((f) => JSON.parse(readFileSync(join(pack, "entities", f)))["minecraft:entity"]).map((e) => [e.description.identifier, e.components]));
const entityProps = Object.fromEntries(list("entities").map((f) => JSON.parse(readFileSync(join(pack, "entities", f)))["minecraft:entity"].description).map((d) => [d.identifier, d.properties]));
const signal = () => { const all = []; return { subscribe: (f) => all.push(f), fire: (e) => all.forEach((f) => f(e)) }; };
const signals = () => new Proxy({}, { get: (t, k) => (t[k] ??= signal()) });
const components = {}, itemParts = {}, props = new Map(), intervals = [], timeouts = [];
class ItemStack {
  constructor(typeId, amount = 1) { Object.assign(this, { typeId, amount, lore: [] }); }
  getLore() { return [...this.lore]; }
  setLore(l) { this.lore = [...l]; }
  get maxAmount() { return /sword|pickaxe|potion/.test(this.typeId) ? 1 : 64; }
  get localizationKey() { return this.typeId; }
  isStackableWith(s) { return this.maxAmount > 1 && s.typeId === this.typeId && s.nameTag === this.nameTag; }
  getComponent(n) { if (n === "minecraft:durability" && this.typeId === "ls:cave_paint") { const s = this; return { maxDurability: 16, get damage() { return s.worn ?? 0; }, set damage(v) { s.worn = v; } }; } return n === "minecraft:durability" && /sword|pickaxe/.test(this.typeId) ? { damage: 0 } : undefined; }
  clone() { const s = new ItemStack(this.typeId, this.amount); s.lore = [...this.lore]; s.nameTag = this.nameTag; s.worn = this.worn; return s; }
}
class Perm {
  constructor(id, states) { this.type = { id }; this.states = states; }
  getAllStates() { return { ...this.states }; }
  getState(k) { return this.states[k]; }
  withState(k, v) {
    const ok = blocks[this.type.id].description.states?.[k];
    if (!ok?.includes(v)) throw new Error(`${this.type.id} has no ${k} = ${v}`);
    return new Perm(this.type.id, { ...this.states, [k]: v });
  }
}
const grid = new Map(), key = (p) => `${p.x},${p.y},${p.z}`, AIR = new Perm("minecraft:air", {});
const parts = (id) => Object.entries(blocks[id]?.components ?? {}).filter(([k]) => components[k]).map(([k, v]) => [components[k], { params: v }]);
class Block {
  constructor(p) { Object.assign(this, { x: Math.floor(p.x), y: Math.floor(p.y), z: Math.floor(p.z), dimension: dim }); }
  get permutation() { return grid.get(key(this)) ?? AIR; }
  get typeId() { return this.permutation.type.id; }
  get isAir() { return this.typeId === "minecraft:air"; }
  center() { return { x: this.x + 0.5, y: this.y + 0.5, z: this.z + 0.5 }; }
  offset(d) { return new Block({ x: this.x + d.x, y: this.y + d.y, z: this.z + d.z }); }
  setPermutation(p) {
    const was = this.permutation; grid.set(key(this), p);
    if (was.type.id === p.type.id) return;
    for (const [c, a] of parts(was.type.id)) c.onBreak?.({ block: this, dimension: dim, brokenBlockPermutation: was }, a);
    for (const [c, a] of parts(p.type.id)) c.onPlace?.({ block: this, dimension: dim, previousBlock: was }, a);
  }
  setType(id) { this.setPermutation(id === "minecraft:air" ? AIR : new Perm(id, {})); }
}
class Box {
  constructor(size) { this.size = size; this.s = Array(size); }
  getItem(i) { return this.s[i]?.clone(); }
  clearAll() { this.s.fill(undefined); }
  addItem(s) {
    let left = s.amount;
    for (let i = 0; i < this.size && left; i++) if (this.s[i]?.isStackableWith(s)) { const n = Math.min(left, s.maxAmount - this.s[i].amount); this.s[i].amount += n; left -= n; }
    for (let i = 0; i < this.size && left; i++) if (!this.s[i]) { this.s[i] = s.clone(); this.s[i].amount = Math.min(left, s.maxAmount); left -= this.s[i].amount; }
    if (!left) return undefined;
    const over = s.clone(); over.amount = left; return over;
  }
  setItem(i, s) { if (i < 0 || i >= this.size) throw new Error("slot " + i); this.s[i] = s?.clone(); }
}
let live = [], serial = 0, dropped = [], sounds = [];
class Entity {
  constructor(typeId, location) {
    Object.assign(this, { typeId, location: { ...location }, id: String(++serial), dimension: dim, isValid: true, props: {}, riders: [] });
    const c = entities[typeId]; if (!c) throw new Error("no entity " + typeId);
    if (c["minecraft:inventory"]) this.box = new Box(c["minecraft:inventory"].inventory_size);
  }
  getComponent(n) { return n === "minecraft:inventory" && this.box ? { container: this.box } : n === "minecraft:rideable" ? { getRiders: () => this.riders, addRider: (r) => { this.riders.push(r); r.riding = this; return true; } } : undefined; }
  getDynamicProperty(k) { return this.props[k]; }
  setDynamicProperty(k, v) { this.props[k] = v; }
  setProperty(k, v) { const p = entityProps[this.typeId]?.[k]; if (!p || (p.range ? v < p.range[0] || v > p.range[1] : typeof v !== "boolean")) throw new Error(`${this.typeId} has no ${k} = ${v}`); (this.look ??= {})[k] = v; }
  setRotation(r) { this.rotation = r; }
  teleport(l) { this.location = { ...l }; }
  runCommand(c) { this.ran = c; }
  remove() { this.isValid = false; live = live.filter((e) => e !== this); for (const r of this.riders) r.riding = undefined; }
}
const dim = {
  id: "minecraft:overworld", heightRange: { min: -64, max: 320 }, getBlock: (p) => new Block(p), playSound: (s) => sounds.push(s), runCommand: (c) => { const [, x, y, z] = c.match(/^setblock (\S+) (\S+) (\S+) air destroy$/), b = new Block({ x: +x, y: +y, z: +z }); dropped.push([new ItemStack(b.typeId), b]); b.setType("minecraft:air"); },
  spawnEntity: (t, l) => { const e = new Entity(t, l); live.push(e); return e; },
  spawnItem: (s, l) => dropped.push([s.clone(), l]),
  getEntities: ({ type, location: l, maxDistance: d = 1e9 }) => live.filter((e) => e.typeId === type && (!l || Math.hypot(e.location.x - l.x, e.location.y - l.y, e.location.z - l.z) <= d)),
};
const player = { id: "p", typeId: "minecraft:player", isValid: true, dimension: dim, location: { x: 0.5, y: 0, z: -2 }, rot: { x: 0, y: 0 }, mode: "Survival",
  getRotation() { return this.rot; }, getGameMode() { return this.mode; }, getBlockFromViewDirection() { return this.aim && { block: new Block(this.aim) }; }, hand: undefined,
  getComponent(n) { return n === "minecraft:riding" ? this.riding : n === "minecraft:equippable" ? { getEquipment: () => this.hand, getEquipmentSlot: () => ({ get amount() { return player.hand.amount; }, set amount(v) { player.hand.amount = v; }, setItem: (i) => (player.hand = i) }) } : undefined; } };
const world = { beforeEvents: signals(), afterEvents: signals(), getDynamicPropertyIds: () => [...props.keys()], getAllPlayers: () => [player], getDimension: () => dim, getDynamicProperty: (k) => props.get(k), setDynamicProperty: (k, v) => props.set(k, v) };
const said = [];
const system = { currentTick: 0, beforeEvents: signals(), afterEvents: { scriptEventReceive: signal() }, sendScriptEvent: (id, text) => said.push([id, text]), runInterval: (f) => intervals.push(f), run: (f) => timeouts.push([system.currentTick + 1, f]), runTimeout: (f, t = 1) => timeouts.push([system.currentTick + Math.max(t, 1), f]) };
globalThis.mc = { world, system, ItemStack, BlockTypes: { get: (id) => (blocks[id] || /cobblestone|dirt|stone|torch/.test(id) ? { id } : undefined) }, BlockPermutation: { resolve: (id, st) => new Perm(id, { ...st }) } };
let failed = 0, warned = 0;
console.warn = (m) => { warned++; console.log("WARN " + m); };
const ok = (yes, claim, seen = "") => { if (!yes) failed++; console.log(`${yes ? "ok  " : "FAIL"} ${claim}  (${typeof seen === "string" ? seen : JSON.stringify(seen)})`); };
function go(n = 1) {
  for (; n > 0; n--) {
    system.currentTick++;
    for (const f of intervals) f();
    for (const t of timeouts.splice(0)) t[0] <= system.currentTick ? t[1]() : timeouts.push(t);
    if (system.currentTick % 20 === 0) for (const [k, p] of [...grid]) if (/_stove$|:stove$|grill$|heater/.test(p.type.id) || p.states["lf:open"] || p.states["ls:open"]) { const [x, y, z] = k.split(",").map(Number); for (const [c, a] of parts(p.type.id)) c.onTick?.({ block: new Block({ x, y, z }), dimension: dim }, a); }
  }
}
function place(id, p, facing = "north") {
  const d = blocks[id].description, perm = new Perm(id, { ...(d.traits ? { "minecraft:cardinal_direction": facing } : {}), ...Object.fromEntries(Object.entries(d.states ?? {}).map(([k, v]) => [k, v[0]])) }), block = new Block(p), e = { block, permutationToPlace: perm, cancel: false };
  for (const [c, a] of parts(id)) c.beforeOnPlayerPlace?.(e, a);
  if (e.cancel) return false;
  block.setPermutation(perm); world.afterEvents.playerPlaceBlock.fire({ player, block }); return true;
}
const click = (p) => { const block = new Block(p); for (const [c, a] of parts(block.typeId)) c.onPlayerInteract?.({ block, dimension: dim, player }, a); };
let inside;
const touch = (e) => { inside = e; world.afterEvents.entityContainerOpened.fire({ entity: e, openSource: { entity: player } }); go(2); };
const leave = () => { world.afterEvents.entityContainerClosed.fire({ entity: inside, closeSource: { entity: player } }); go(15); };
const hit = (e) => world.afterEvents.entityHitEntity.fire({ damagingEntity: player, hitEntity: e });
const state = (p, k) => new Block(p).permutation.getState("lf:" + k), type = (p) => new Block(p).typeId;
const clear = () => { grid.clear(); live = []; dropped = []; };
const got = () => Object.fromEntries(dropped.map(([s]) => [s.typeId, s.amount]));

await import(pathToFileURL(join(dir, "scripts/main.js")));
system.beforeEvents.startup.fire({ blockComponentRegistry: { registerCustomComponent: (n, c) => (components[n] = c) }, itemComponentRegistry: { registerCustomComponent: (n, c) => (itemParts[n] = c) } });
world.afterEvents.worldLoad.fire({});

const O = { x: 0, y: 0, z: 0 }, S = { north: [0, -1], east: [1, 0], south: [0, 1], west: [-1, 0] }, R = Object.keys(S), turn = (f, n) => R[(R.indexOf(f) + n + 4) % 4], step = (f) => ({ x: S[f][0], y: 0, z: S[f][1] });
for (const b of Object.values(blocks)) for (const k of Object.keys(b.components)) if (k.startsWith("lf:") && !components[k]) ok(false, "every custom component exists", k); else if (components[k]?.onTick && !b.components["minecraft:tick"]) ok(false, "what ticks has a timer", b.description.identifier + " " + k);

// ---------------------------------------------------------------- couches and tables
const ends = (p) => `${state(p, "left")}${state(p, "right")}`;
for (const f of R) {
  clear(); const l = step(turn(f, -1)), r = step(turn(f, 1)), front = step(f);
  place("lf:red_couch", O, f); const one = ends(O);
  place("lf:blue_couch", l, f); place("lf:red_couch", r, f);
  ok(one === "00" && ends(l) + ends(O) + ends(r) === "011110", "three couches make a long one, facing " + f, `${ends(l)} ${ends(O)} ${ends(r)}`);
  new Block(l).setType("minecraft:air"); place("lf:red_couch", front, turn(f, 1));
  ok(ends(front) + ends(O) + ends(r) === "012110", "and a corner to the left", `${ends(front)} ${ends(O)} ${ends(r)}`);
  new Block(front).setType("minecraft:air"); new Block(r).setType("minecraft:air"); ok(ends(O) === "00", "and end in arms again", ends(O));
  place("lf:red_couch", l, f); place("lf:red_couch", front, turn(f, -1));
  ok(ends(l) + ends(O) + ends(front) === "011210", "and a corner to the right", `${ends(l)} ${ends(O)} ${ends(front)}`);
}
clear(); place("lf:white_couch", O, "west"); place("lf:white_couch", step("north"), "west"); { const was = ends(O); player.hand = new ItemStack("minecraft:cyan_dye", 2); click(O); click(O);
  ok(type(O) === "lf:cyan_couch" && ends(O) === was && was !== "00" && player.hand.amount === 1 && !player.riding, "a dye colors one couch, once, and it stays joined", player.hand.amount + " left"); click(step("north")); ok(!player.hand, "the last dye is used up"); }
clear(); place("lf:oak_table", O); place("lf:oak_table", step("east")); place("lf:birch_table", step("west"));
ok(state(O, "east") && !state(O, "west") && state(step("east"), "west"), "tables join their own kind");
new Block(step("east")).setType("minecraft:air"); ok(!state(O, "east"), "and get their legs back");

// ---------------------------------------------------------------- sitting and lights
for (const id of ["lf:oak_chair", "lf:red_couch"]) {
  clear(); place(id, O, "east"); click(O);
  ok(player.riding?.typeId === "lf:seat" && player.riding.rotation.y === -90, "sits on " + id, player.riding?.location);
  go(30); ok(player.riding, "and stays"); player.riding.riders = []; player.riding = undefined; go(11); ok(!live.length, "the seat goes when they get up");
  click(O); new Block(O).setType("minecraft:air"); go(11); ok(!live.length && !player.riding, "or when it is taken away");
}
clear(); place("lf:lamp", O); click(O); const off = state(O, "lit"); click(O); ok(off === false && state(O, "lit") === true, "a lamp turns off and on");
{
  const stone = new Perm("minecraft:stone", {}), glows = () => [...grid].filter(([, p]) => p.type.id === "lf:glow").map(([k]) => k.split(",").map(Number));
  const ticks = () => { for (const [x, y, z] of [...grid.keys()].map((k) => k.split(",").map(Number))) { const block = new Block({ x, y, z }); for (const [c, a] of parts(block.typeId)) c.onTick?.({ block, dimension: dim }, a); } };
  const room = (r, high) => { clear(); for (let x = -r - 1; x <= r + 1; x++) for (let z = -r - 1; z <= r + 1; z++) for (let y = -high; y <= 1; y++) if (Math.max(Math.abs(x), Math.abs(z)) > r || y === 1 || y === -high) grid.set(`${x},${y},${z}`, stone); };
  // How bright the floor is: light loses one with every step.
  const floor = (r, high) => { const from = [[0, 0, 0], ...glows()]; let least = 15; for (let x = -r; x <= r; x++) for (let z = -r; z <= r; z++) least = Math.min(least, Math.max(...from.map(([a, b, c]) => 15 - Math.abs(a - x) - Math.abs(b + high - 1) - Math.abs(c - z)))); return least; };
  for (const [r, high] of [[3, 4], [7, 4], [7, 9]]) {
    room(r, high); place("lf:iron_chandelier", O); const all = glows();
    ok(floor(r, high) >= (high > 4 ? 7 : 8) && all.every(([x, , z]) => Math.max(Math.abs(x), Math.abs(z)) <= r), `a chandelier lights a room ${2 * r + 1} wide and ${high} high, and nothing outside`, `darkest floor ${floor(r, high)}, ${all.length} lights`);
    ticks(); ok(glows().length === all.length, "and goes on");
  }
  click(O); ok(!glows().length, "off is off"); click(O); ok(glows().length === 16, "and on again", glows().length);
  for (let z = -7; z <= 7; z++) for (let y = -8; y <= 0; y++) grid.set(`4,${y},${z}`, stone);
  ticks(); ticks(); ok(glows().every(([x]) => x < 4), "a new wall keeps the light in");
  new Block(O).setType("minecraft:air"); ticks(); ok(!glows().length, "no chandelier, no light", glows().length);
}

// ---------------------------------------------------------------- storage
const mark = (d) => "\u00a7r\u00a77Spoils in 10 days" + [...d.toString(16)].map((c) => "\u00a7" + c).join(""), date = (s) => parseInt(s.lore[0].match(/(?:\u00a7[0-9a-f])+$/)[0].replaceAll("\u00a7", ""), 16);
const bread = (n = 5) => { const s = new ItemStack("minecraft:bread", n); s.setLore([mark(500000)]); return s; };
for (const [id, slower] of [["lf:oak_nightstand", 1], ["lf:fridge", 12], ["lf:freezer", 30]]) {
  clear(); const up = { x: 0, y: 1, z: 0 }; place(id, O); const e = live[0];
  ok(live.length === 1 && type(up) === (id === "lf:fridge" ? id : "minecraft:air"), "placed " + id, e.typeId);
  touch(e); ok(state(O, "open"), "it opens"); go(60); ok(state(O, "open"), "and stays open while somebody looks inside"); e.box.setItem(0, bread()); const began = system.currentTick - 60; if (slower > 1) {
    ok(e.look["lf:open"] && e.look["lf:facing"] === 2, "the door swings open", e.look);
    world.afterEvents.entityContainerClosed.fire({ entity: e, closeSource: { entity: player } }); go(5); ok(!e.look["lf:open"] && state(O, "open"), "it swings before it is shut");
    touch(e); go(20); ok(e.look["lf:open"] && state(O, "open"), "opened again meanwhile, it stays open");
  }
  leave(); ok(!state(O, "open"), "and shuts");
  go(24000); const spent = system.currentTick - began; hit(e); hit(e); ok(e.isValid, "two hits do nothing"); hit(e);
  const s = dropped.find(([i]) => i.typeId === "minecraft:bread")?.[0], moved = date(s) - 500000, want = spent * (1 - 1 / slower);
  ok(type(O) === "minecraft:air" && type(up) === "minecraft:air" && !live.length && got()[id] === 1 && s.amount === 5 && dropped.length === 2, "the third takes it down, with what was inside", got());
  ok(Math.abs(moved - want) < 5, `a day inside counts as 1/${slower}`, `${moved} of ${spent} ticks saved`);
}
clear(); grid.set("0,1,0", new Perm("minecraft:stone", {})); ok(!place("lf:fridge", O), "a fridge needs two blocks of room");
for (const f of R) for (const side of [-1, 1]) for (const gone of [0, 1]) {
  clear(); const b = step(turn(f, side)); place("lf:freezer", O, f); live[0].box.setItem(3, new ItemStack("minecraft:apple", 9)); place("lf:freezer", b, f);
  const big = live[0]; ok(live.length === 1 && big.box.size === 54 && big.box.s.filter(Boolean).length === 1, `two freezers join, facing ${f}`, big.typeId);
  const mine = big.box.s.findIndex(Boolean) < 27 ? 0 : 27; big.box.setItem((27 - mine) + 5, new ItemStack("minecraft:carrot", 4));
  touch(big); const both = state(O, "open") && state(b, "open"); leave(); player.aim = gone ? b : O; for (let i = 0; i < 3; i++) hit(big);
  const stays = gone ? O : b, food = gone ? "minecraft:apple" : "minecraft:carrot", fell = gone ? "minecraft:carrot" : "minecraft:apple";
  ok(both && type(player.aim) === "minecraft:air" && type(stays) === "lf:freezer" && state(stays, "side") === 0 && live.length === 1 && live[0].box.s.filter(Boolean)[0]?.typeId === food && got()[fell] && got()["lf:freezer"] === 1 && dropped.length === 2, "one half goes, the other keeps its food", got());
}
// ---------------------------------------------------------------- the stove
const { MEALS } = await import(pathToFileURL(join(dir, "scripts/meals.js")));
for (const [dish, needs] of MEALS) {
  clear(); place("lf:stove", O); const box = live[0].box; needs.forEach(([ids, n], i) => box.setItem(i, new ItemStack(ids[0], n))); box.setItem(20, new ItemStack("minecraft:charcoal"));
  go(140); ok(box.s.filter(Boolean).length === 1 && box.s.find(Boolean).typeId === dish, "the stove makes " + dish, box.s.filter(Boolean).map((s) => s.typeId));
}

// ---------------------------------------------------------------- the patio
for (const id of ["lf:kettle_grill", "lf:grill"]) {
  clear(); place(id, O); const e = live[0]; ok(e?.typeId === id + "_store", "placed " + id, e?.typeId); touch(e); ok(state(O, "open"), "its lid opens");
  [["porkchop", 2], ["sugar", 1], ["charcoal", 1], ["beef", 1]].forEach(([n, k], i) => e.box.setItem(i, new ItemStack("minecraft:" + n, k))); go(60); ok(!state(O, "lit"), "an open one does not cook");
  leave(); ok(!state(O, "open"), "and shuts"); go(40); ok(state(O, "lit"), "it burns"); go(240); const in_ = e.box.s.filter(Boolean).map((s) => s.typeId).sort();
  ok(in_.join() === "lf:barbecue_ribs,minecraft:cooked_beef" && !state(O, "lit"), "ribs and a steak, then it goes out", in_);
  for (let i = 0; i < 3; i++) hit(e); ok(type(O) === "minecraft:air" && !live.length && got()[id] === 1 && dropped.length === 3, "three hits take it down with what was inside", got());
}
{ clear(); const up = { x: 0, y: 1, z: 0 }; place("lf:red_parasol", O); ok(type(up) === "lf:red_parasol" && state(up, "top") && state(up, "open"), "a parasol is two blocks tall and open");
  click(O); ok(!state(O, "open") && !state(up, "open"), "a click below folds it"); click(up); ok(state(O, "open") && state(up, "open"), "a click above opens it");
  new Block(up).setType("minecraft:air"); ok(type(O) === "minecraft:air", "it goes as a whole"); place("lf:red_parasol", O); new Block(O).setType("minecraft:air"); ok(type(up) === "minecraft:air", "from below, too");
  place("lf:floor_lamp", O); new Block(O).setType("minecraft:air"); ok(type(up) === "minecraft:air", "and so does a floor lamp"); grid.set("0,1,0", new Perm("minecraft:stone", {})); ok(!place("lf:red_parasol", O), "a parasol needs two blocks of room");
  clear(); place("lf:fire_pit", O); click(O); ok(!state(O, "lit"), "a click puts the fire out"); click(O); ok(state(O, "lit"), "and lights it");
  clear(); place("lf:patio_table", O); place("lf:patio_table", step("east")); ok(state(O, "east") && state(step("east"), "west"), "patio tables join");
  clear(); place("lf:red_patio_chair", O, "west"); player.hand = new ItemStack("minecraft:light_blue_dye", 1); click(O); ok(type(O) === "lf:light_blue_patio_chair" && !player.hand && !player.riding && new Block(O).permutation.getState("minecraft:cardinal_direction") === "west", "a dye colors the cushion", type(O));
  for (const id of ["lf:light_blue_patio_chair", "lf:oak_garden_chair"]) { clear(); place(id, O, "east"); click(O); ok(player.riding?.typeId === "lf:seat", "sits on " + id); player.riding.riders = []; player.riding = undefined; go(11); } }

// ---------------------------------------------------------------- the newer fridge and freezer
const own = (p, k) => new Block(p).permutation.getState("ls:" + k);
for (const [id, slower] of [["ls:fridge", 12], ["ls:freezer", 30]]) {
  clear(); place(id, O); const e = live[0]; touch(e); ok(own(O, "open"), id + " opens"); e.box.setItem(0, bread()); const began = system.currentTick; leave(); go(20); ok(!own(O, "open"), "and shuts");
  go(24000); for (let i = 0; i < 3; i++) hit(e); const s = dropped.find(([i]) => i.typeId === "minecraft:bread")?.[0], spent = system.currentTick - began, moved = date(s) - 500000;
  ok(!live.length && got()[id] === 1 && Math.abs(moved - spent * (1 - 1 / slower)) < 5, `it keeps food ${slower} times longer`, `${moved} of ${spent} ticks saved`);
}
clear(); place("ls:freezer", O, "north"); place("ls:freezer", { x: 1, y: 0, z: 0 }, "north"); ok(live.length === 1 && live[0].box.size === 54, "two freezers join", live.map((e) => e.typeId));

// ---------------------------------------------------------------- heaters
{
  clear(); said.length = 0; const bag = new Box(36), get = player.getComponent; let bar = "";
  Object.assign(player, { selectedSlotIndex: 0, onScreenDisplay: { setActionBar: (t) => (bar = t) }, getComponent(n) { return n === "minecraft:inventory" ? { container: bag } : get.call(this, n); } });
  const tend = (p = O) => { const e = { player, block: new Block(p), itemStack: bag.getItem(0), isFirstEvent: true, cancel: false }; world.beforeEvents.playerInteractWithBlock.fire(e); go(2); return e.cancel; };
  place("ls:heater", O); ok(tend() && !own(O, "lit"), "an empty heater stays off", bar);
  bag.setItem(0, new ItemStack("minecraft:coal", 12)); for (let i = 0; i < 12; i++) tend(); ok(own(O, "lit") && bag.getItem(0).amount <= 3, "coal lights it, and it takes no more than fits", bar);
  go(20); ok(said.some(([i, m]) => i === "ls:heat" && m === "[0,0,0,0]") && said.some(([i]) => i === "ls:land_changed"), "and it tells the seasons", said.at(-1));
  const b = { x: 1, y: 0, z: 0 }; place("ls:heater", b); ok(own(O, "side") && own(b, "side") && own(b, "lit"), "a second one joins it and burns"); said.length = 0; go(20); ok(said.some(([i, m]) => i === "ls:heat" && m.endsWith(",1]")), "and it says that they are two", said.at(-1));
  bag.setItem(0, undefined); tend(); ok(!own(O, "lit") && !own(b, "lit"), "one click turns both off", bar);
  const was = new Block(O).permutation; new Block(O).setType("minecraft:air"); dropped = []; world.afterEvents.playerBreakBlock.fire({ player, block: new Block(O), brokenBlockPermutation: was });
  ok(got()["minecraft:coal"] >= 3 && own(b, "side") === 0, "taken away, its coal falls out and the other stands alone", got());
  clear(); place("ls:heater", { x: 9, y: 0, z: 0 }); system.afterEvents.scriptEventReceive.fire({ id: "ls:heaters", message: '[["19,0,0",48000]]' }); ok(said.at(-1)[0] === "ls:heaters_taken", "it takes over the coal of old heaters");
  grid.set("19,0,0", new Perm("ls:heater", { "ls:lit": false, "ls:side": 0, "minecraft:cardinal_direction": "north" })); tend({ x: 19, y: 0, z: 0 }); ok(own({ x: 19, y: 0, z: 0 }, "lit") && /40 minutes/.test(bar), "and they burn on", bar);
  system.afterEvents.scriptEventReceive.fire({ id: "ls:winter", message: "3" }); player.getComponent = get;
}
// ---------------------------------------------------------------- shelves, crates and lights from the Stone Age Mod
{
  const bag = new Box(36), get = player.getComponent, shows = () => live.filter((e) => e.typeId === "flintfall:show"), stores = () => live.filter((e) => e.typeId === "lf:home_store"); let bar;
  Object.assign(player, { selectedSlotIndex: 0, isSneaking: false, onScreenDisplay: { setActionBar: (t) => (bar = t) }, getComponent(n) { return n === "minecraft:inventory" ? { container: bag } : get.call(this, n); } });
  const hand = (s) => { bag.clearAll(); bag.setItem(0, s); }, use = (at = { x: 0.5, y: 0.5, z: 0.5 }) => { const e = { player, block: new Block(O), itemStack: bag.getItem(0), faceLocation: { ...at, y: 1 - at.y } /* upside down, as in the real game */, isFirstEvent: true, cancel: false }; world.beforeEvents.playerInteractWithBlock.fire(e); go(2); return e.cancel; };
  const smash = (p) => { const block = new Block(p), was = block.permutation; block.setType("minecraft:air"); world.afterEvents.playerBreakBlock.fire({ player, block, brokenBlockPermutation: was }); };
  const count = (id) => bag.s.filter((s) => s?.typeId === id).reduce((n, s) => n + s.amount, 0);
  for (const f of R) {
    clear(); place("flintfall:shelf", O, f); const [fx, fz] = S[f], spot = (right, up) => ({ x: 0.5 + (right ? fz : -fz) * 0.3, y: up ? 0.8 : 0.2, z: 0.5 + (right ? -fx : fx) * 0.3 });
    const things = ["minecraft:apple", "minecraft:potion", "minecraft:bread", "minecraft:carrot"]; things.forEach((id, i) => { const s = new ItemStack(id, i === 1 ? 1 : 5); s.nameTag = "mine " + i; hand(s); use(spot(i % 2, i > 1)); });
    ok(!bag.getItem(0) && shows().length === 4 && things.every((id, i) => stores()[0].box.s[i].typeId === id), `a shelf facing ${f} shows four things where they were put`, shows().map((e) => e.ran.split(" ").at(-1)));
    const [a, b] = shows().map((e) => e.location); ok((b.x - a.x) * fz - (b.z - a.z) * fx > 0.4 && shows().every((e) => (e.location.x - 0.5) * fx + (e.location.z - 0.5) * fz < 0), "left is left, and they stand on the shelf", [a, b]);
    use(spot(1, 0)); ok(bag.getItem(0)?.typeId === "minecraft:potion" && bag.getItem(0).nameTag === "mine 1" && shows().length === 3, "a click takes it back as it was", bag.getItem(0)?.nameTag);
    smash(O); ok(!live.length && got()["minecraft:apple"] === 5 && dropped.length === 3, "taken down, the rest falls out", got());
  }
  clear(); place("flintfall:tool_rack", O); hand(new ItemStack("minecraft:apple", 3)); use(); ok(bag.getItem(0)?.amount === 3 && !live.length, "a tool rack takes no apples", bar); hand(new ItemStack("minecraft:iron_sword")); use(); ok(!bag.getItem(0) && shows().length === 1, "but a sword");
  new Block(O).setType("minecraft:air"); go(20); ok(!live.length && got()["minecraft:iron_sword"] === 1, "blown up, it drops the sword");
  clear(); place("flintfall:crate", O); for (let i = 0; i < 33; i++) { hand(new ItemStack("minecraft:cobblestone", 64)); use(); }
  ok(bag.getItem(0)?.amount === 64 && bar.rawtext[1].text === ": 2048/2048", "a crate holds 32 stacks and no more", bar); hand(new ItemStack("minecraft:dirt", 5)); use(); ok(bag.getItem(0).amount === 5, "of one kind");
  hand(undefined); use(); const stack = count("minecraft:cobblestone"); player.isSneaking = true; hand(undefined); use(); ok(stack === 64 && count("minecraft:cobblestone") === 1 && bar.rawtext[1].text === ": 1983/2048", "an empty hand takes a stack, a sneaking one a single piece", bar.rawtext[1].text);
  hand(new ItemStack("minecraft:cobblestone", 9)); ok(!use(), "sneaking, you can build against it"); player.isSneaking = false; smash(O); ok(!live.length && dropped.reduce((n, [s]) => n + s.amount, 0) === 1983, "and it all falls out", dropped.length + " piles");
  for (const [id, size] of [["trunk", 54], ["reed_basket", 9], ["storage_vessel", 27]]) {
    clear(); place("flintfall:" + id, O); const e = live[0]; touch(e); e.box.setItem(size - 1, new ItemStack("minecraft:apple", 7)); leave(); for (let i = 0; i < 3; i++) hit(e);
    ok(e.box.size === size && type(O) === "minecraft:air" && !live.length && got()["minecraft:apple"] === 7 && got()["flintfall:" + id] === 1, `a ${id} opens, keeps ${size} slots and comes down whole`, got());
  }
  { // The storage pot: like the vessel, but its lid comes off.
    clear(); place("lf:storage_pot", O, "east"); const e = live[0]; touch(e); const off = state(O, "open"); e.box.setItem(26, new ItemStack("minecraft:apple", 7)); leave(); const on = !state(O, "open"); for (let i = 0; i < 3; i++) hit(e);
    ok(off && on && e.typeId === "lf:pot_store" && type(O) === "minecraft:air" && !live.length && got()["minecraft:apple"] === 7 && got()["lf:storage_pot"] === 1, "a storage pot loses its lid, gets it back and comes down whole", got());
  }
  const stone = new Perm("minecraft:stone", {});
  { // Cave paint
    const paints = (p, face) => itemParts["lf:paints"].onUseOn({ source: player, block: new Block(p), blockFace: face }), worn = () => bag.getItem(0)?.worn ?? 0, all = new Set();
    const SIDES = { North: { x: 0, y: 0, z: -1 }, East: { x: 1, y: 0, z: 0 }, South: { x: 0, y: 0, z: 1 }, West: { x: -1, y: 0, z: 0 } };
    for (const [face, p] of Object.entries(SIDES)) {
      clear(); grid.set(key(O), stone); hand(new ItemStack("ls:cave_paint")); paints(O, face); const there = type(p); for (let i = 0; i < 8; i++) { all.add(new Block(p).permutation.getState("ls:design")); paints(p, face); }
      const kept = type(p), used = worn(); smash(O); ok(there === "ls:cave_painting" && kept === there && used === 9 && type(p) === "minecraft:air" && !dropped.length, `a painting on the ${face} side stays until its wall goes`, used);
    }
    ok(all.size === 8, "there are eight to go through", [...all]);
    clear(); grid.set(key(O), stone); hand(new ItemStack("ls:cave_paint")); paints(O, "Up"); grid.set("1,0,0", stone); paints(O, "East"); ok(grid.size === 2 && worn() === 0 && type({ x: 1, y: 0, z: 0 }) === "minecraft:stone", "not on a floor, and nothing is painted over");
    clear(); grid.set(key(O), new Perm("minecraft:oak_fence", {})); paints(O, "East"); ok(grid.size === 1, "nor on a fence");
    clear(); grid.set(key(O), stone); hand(new ItemStack("ls:cave_paint")); paints(O, "East"); for (let i = 0; i < 15; i++) paints(SIDES.East, "East"); ok(!bag.getItem(0), "the paint lasts sixteen times");
  }
  for (const [id, on] of [["brass_chandelier", { x: 0, y: 1, z: 0 }], ["antler_chandelier", { x: 0, y: 1, z: 0 }], ["glass_lamp", { x: 0, y: -1, z: 0 }], ["candle_sconce", { x: 0, y: 0, z: 1 }]]) {
    clear(); place("flintfall:" + id, O); const alone = type(O); clear(); grid.set(key(on), stone); place("flintfall:" + id, O); const there = type(O); smash(on);
    ok(alone === "minecraft:air" && there === "flintfall:" + id && type(O) === "minecraft:air" && got()["flintfall:" + id] === 1, `a ${id} needs something to hold it, and falls without`);
  }
  player.getComponent = get;
}
// ---------------------------------------------------------------- the decorations of tools/pieces.py
{
  const { KINDS } = await import(pathToFileURL(join(dir, "scripts/pieces_data.js")));
  const stone = new Perm("minecraft:stone", {}), get = player.getComponent, AT = { x: 0, y: 0, z: 0 }, holds = { wall: { x: 0, y: 0, z: 1 }, floor: { x: 0, y: -1, z: 0 }, ceiling: { x: 0, y: 1, z: 0 } };
  const spots = (id) => [...grid].filter(([, p]) => p.type.id === id).map(([k]) => k), at = (k) => { const [x, y, z] = k.split(",").map(Number); return { x, y, z }; };
  const put = (id, k, f = "north") => { clear(); if (k.mount) { const h = holds[k.mount], [dx, dz] = S[turn(f, 2)]; grid.set(k.mount === "wall" ? `${dx},0,${dz}` : key(h), stone); } return place(id, AT, f); };
  const told = []; player.onScreenDisplay = { setActionBar: (s) => told.push(s) }; player.isSneaking = false; player.hand = undefined; world.getTimeOfDay = () => 1000; player.setSpawnPoint = (p) => (player.spawn = p); player.teleport = (l) => (player.location = { ...l }); player.playAnimation = () => {}; player.camera = { fade() {} };
  dim.runCommand = ((old) => (c) => (c.includes("stopsound") ? { successCount: 0 } : old(c)))(dim.runCommand); dim.setWeather = () => {};
  player.getComponent = function (n) { return n === "minecraft:riding" ? this.riding : get.call(this, n); };
  const bad = []; let n = 0, clicks = 0;
  for (const [kind, k] of Object.entries(KINDS)) for (const [i, name] of k.ids.entries()) {
    const id = "lf:" + name, size = k.cells?.length ?? 1; n++;
    if (!blocks[id]) { bad.push(id + " is no block"); continue; }
    for (const f of i ? ["north"] : R) for (let by = 0; by < (i || f !== "north" ? 1 : size); by++) {
      if (!put(id, k, f) || spots(id).length !== size) { bad.push(`${id} has ${spots(id).length} blocks facing ${f}`); continue; }
      if (k.store && live.length !== 1) bad.push(id + " has no room inside");
      new Block(at(spots(id)[by])).setType("minecraft:air"); if (spots(id).length) bad.push(`${id} leaves ${spots(id).length}`);
    }
    if (i) continue;
    if (k.mount) { clear(); if (place(id, AT)) bad.push(id + " floats"); put(id, k); const [h] = [...grid].find(([, p]) => p === stone); const b = new Block(at(h)); b.setType("minecraft:air"); world.afterEvents.playerBreakBlock.fire({ player, block: b, brokenBlockPermutation: stone }); if (spots(id).length || got()[id] !== 1) bad.push(id + " does not fall"); }
    if (size > 1) { clear(); grid.set(key({ x: k.cells.at(-1)[0], y: k.cells.at(-1)[1], z: k.cells.at(-1)[2] }), stone); if (place(id, AT) !== false) bad.push(id + " needs room"); }
    if (k.dye) { put(id, k); player.hand = new ItemStack("minecraft:lime_dye", 2); const was = spots(id); click(at(was.at(-1))); if (spots(`lf:lime_${kind}`).join() !== was.join() || player.hand.amount !== 1) bad.push(id + " takes no dye"); player.hand = undefined; }
    if (k.sits) { put(id, k); let seats = 0; const all = spots(id); for (const p of all) { click(at(p)); if (player.riding) { seats++; player.riding.remove(); player.riding = undefined; } } const want = all.filter((_, c) => k.sits[c] || k.sits.some((s, o) => s && k.cells?.[o][0] === k.cells?.[c][0] && k.cells?.[o][2] === k.cells?.[c][2])).length; if (seats !== want || !want) bad.push(`${id} seats ${seats} of ${want}`); player.isSneaking = !!k.toggle; }
    if ((k.toggle || k.pick) && !k.clock && !k.store && (!k.sits || k.toggle)) { put(id, k); const s = "lf:" + (k.toggle ?? "pick"), was = new Block(AT).permutation.getState(s), times = k.toggle ? 2 : k.pick; clicks++;
      for (let c = 1; c <= times; c++) { click(at(spots(id).at(-1))); const now = spots(id).map((p) => new Block(at(p)).permutation.getState(s)); if (new Set(now).size !== 1 || (now[0] === was) !== (c === times)) bad.push(`${id} after click ${c}: ${now}`); } }
    player.isSneaking = false;
  }
  ok(!bad.length && n === 566, "all decorations go down, change and come up whole", bad.length ? bad.slice(0, 12) : `${n} blocks, ${clicks} kinds to click`);
  clear(); for (const [x, y] of [[0, 1], [1, 1], [0, 0], [1, 0]]) place(x ? "lf:blue_curtain" : "lf:red_curtain", { x, y, z: 0 });
  const st = (x, y) => ["left", "right", "up", "open"].map((s) => +state({ x, y, z: 0 }, s)).join(""), before = [st(0, 0), st(1, 0), st(0, 1), st(1, 1)]; click({ x: 1, y: 0, z: 0 });
  ok(before.join() === "0110,1010,0100,1000" && [st(0, 0), st(1, 1)].join() === "0111,1001", "curtains hang together and open together", before);
  clear(); for (const [x, z] of [[0, 0], [1, 0], [0, 1]]) place("lf:red_rug", { x, y: 0, z }); grid.set("0,-1,0", stone); clear(); for (const p of ["0,-1,0", "1,-1,0", "0,-1,1"]) grid.set(p, stone); for (const [x, z] of [[0, 0], [1, 0], [0, 1]]) place("lf:red_rug", { x, y: 0, z });
  ok(state(AT, "east") && state(AT, "south") && !state(AT, "north") && state({ x: 1, y: 0, z: 0 }, "west"), "rugs join");
  for (const id of ["oak_wardrobe", "red_mailbox"]) { clear(); place("lf:" + id, AT); const e = live[0]; touch(e); const open = spots("lf:" + id).every((p) => state(at(p), "open")); e.box.setItem(3, new ItemStack("minecraft:apple", 7)); leave(); const shut = spots("lf:" + id).every((p) => !state(at(p), "open")); player.mode = "Survival"; for (let i = 0; i < 3; i++) hit(e); ok(open && shut && !spots("lf:" + id).length && !live.length && got()["minecraft:apple"] === 7 && got()["lf:" + id] === 1 && dropped.length === 2, `a ${id} opens, shuts and comes down whole`, got()); }
  { // Everything of several blocks that a hand breaks from above: the storage drops itself, once.
    clear(); place("lf:oak_wardrobe", AT); const up = new Block({ x: 0, y: 1, z: 0 }), was = up.permutation; up.setType("minecraft:air"); world.afterEvents.playerBreakBlock.fire({ player, block: up, brokenBlockPermutation: was }); ok(got()["lf:oak_wardrobe"] === 1 && dropped.length === 1 && !live.length, "a wardrobe broken at the top drops itself once", got()); }
  clear(); place("lf:red_vending_machine", AT); click(AT); const free = dropped.length; player.hand = new ItemStack("minecraft:emerald", 2); click(AT); ok(!free && dropped.length === 1 && player.hand.amount === 1, "one snack for one emerald", got()); player.hand = undefined;
  let time = 1000, abs = 25000; world.getTimeOfDay = () => time; world.getAbsoluteTime = () => abs; world.setAbsoluteTime = (t) => { abs = t; time = t % 24000; }; const old = dim.getEntities; let monsters = [{}]; dim.getEntities = (q) => (q.families ? monsters : old(q));
  clear(); place("lf:red_framed_bed", AT); player.location = { x: 1.5, y: 0, z: 0.5 }; click(AT); const day = told.at(-1), home = !!player.spawn; time = 14000; abs = 38000; click(AT); const scary = told.at(-1); monsters = []; click(AT); const lies = player.location.z === 1.5; go(130);
  ok(/only at night/.test(day) && home && /monsters/.test(scary) && lies && abs === 48000 && player.location.x === 1.5, "one sleeps through the night in a bed", [day, scary, abs, player.location]);
  dim.getEntities = old; player.getComponent = get;
}
ok(!warned, "no warnings");
console.log(failed ? `${failed} FAILED` : "all ok"); process.exitCode = failed ? 1 : 0;

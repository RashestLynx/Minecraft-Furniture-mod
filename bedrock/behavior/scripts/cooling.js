import { world, system } from "@minecraft/server";

/**
 * Living Seasons makes food go bad. On Bedrock it writes the moment a piece spoils into the line under its name: in
 * words, and exactly, in color codes that do not show. This moves that moment for food in the cold. Packs cannot see
 * each other's clocks, so the time that went by is counted here. Without such a line nothing happens.
 */
const MARK = "\u00a7r\u00a77Spoils ";
const CODE = /(?:\u00a7[0-9a-f])+$/;
let played = 0;

/** Ticks this world has been played, by our count. */
export function start() {
  played = Number(world.getDynamicProperty("played") ?? 0);
}

export function tick() {
  played++;
  if (system.currentTick % 100 === 0) world.setDynamicProperty("played", played);
}

function later(line, ticks) {
  const code = line.match(CODE)?.[0];
  if (!code) return line;
  const date = parseInt(code.replaceAll("\u00a7", ""), 16) + ticks;
  return line.slice(0, -code.length) + [...date.toString(16)].map((c) => "\u00a7" + c).join("");
}

/** Brings the food in this helper up to date. Also before it goes somewhere else. */
export function settle(store, slower) {
  if (slower <= 1) return;
  const c = store.getComponent("minecraft:inventory")?.container, looked = store.getDynamicProperty("looked");
  if (!c) return;
  if (looked !== undefined && played >= looked && played - looked <= 40) return;
  store.setDynamicProperty("looked", played);
  if (looked === undefined || played < looked) return;
  const back = Math.floor(((played - looked) * (slower - 1)) / slower);
  for (let i = 0; i < c.size; i++) {
    const s = c.getItem(i), lore = s?.getLore();
    if (!lore?.some((l) => l.startsWith(MARK))) continue;
    s.setLore(lore.map((l) => (l.startsWith(MARK) ? later(l, back) : l)));
    c.setItem(i, s);
  }
}

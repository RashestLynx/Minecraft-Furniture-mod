import { world, system } from "@minecraft/server";
import { all, adopt } from "./heater.js";

/**
 * What Living Seasons and this one tell each other. Packs on Bedrock cannot see each other, but they can send messages.
 * Without the seasons nobody answers, and a heater is only a lamp that eats coal.
 */
let hard = 2;
/** How hard winter is: 0 is off, 1 easy, 2 normal, 3 hard. */
export const winter = () => hard;

/** A heater burns here right now. Two of them side by side reach farther. */
export const glows = ({ x, y, z }, two) => system.sendScriptEvent("ls:heat", JSON.stringify([x, y, z, two ? 1 : 0]));
/** One went on or off: snow near it melts, or stays. */
export const changed = ({ x, z }) => system.sendScriptEvent("ls:land_changed", JSON.stringify([x, z, 3]));

system.afterEvents.scriptEventReceive.subscribe(({ id, message }) => {
  if (id === "ls:winter") hard = Math.max(0, Math.min(3, Number(message) || 0));
  // Heaters were a part of the seasons once. Those know how much coal was in each.
  else if (id === "ls:heaters") {
    adopt(JSON.parse(message));
    system.sendScriptEvent("ls:heaters_taken", "");
  }
}, { namespaces: ["ls"] });

/** Kept in the world. */
export function remind(name, value) {
  world.setDynamicProperty(name, value.length ? JSON.stringify(value) : undefined);
}

export function reminder(name) {
  const s = world.getDynamicProperty(name);
  return typeof s === "string" ? JSON.parse(s) : undefined;
}

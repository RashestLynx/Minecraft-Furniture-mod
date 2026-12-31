import { world, system } from "@minecraft/server";

/**
 * Beds of our own. Bedrock only lets people sleep in its own beds, so this does what those do: lie down at night, wake up in
 * the morning once everybody in the Overworld is in bed, and come back here after dying.
 */
const inBed = new Map(), DAY = 24000, NIGHT = 12542, MORNING = 23460, LONG = 100;
const say = (p, text) => p.onScreenDisplay.setActionBar(text);

export function lieDown(player, pillow, head) {
  if (!pillow || player.isSneaking || inBed.has(player.id) || player.getComponent("minecraft:riding")) return;
  const { dimension, x, y, z } = pillow, t = world.getTimeOfDay();
  if (dimension.id !== "minecraft:overworld") return say(player, "You can only sleep in the Overworld");
  const { x: px, y: py, z: pz } = player.location;
  player.setSpawnPoint({ dimension, x: Math.floor(px), y: Math.floor(py + 0.01), z: Math.floor(pz) });
  if (t < NIGHT || t > MORNING) return say(player, "Respawn point set. You can sleep only at night");
  if (dimension.getEntities({ families: ["monster"], location: { x, y, z }, maxDistance: 8 }).length) return say(player, "You may not rest now, there are monsters nearby");
  // On the back, so whoever lies there looks from the pillow to the feet.
  const yaw = { north: 0, south: 180, west: -90, east: 90 }[head];
  const lie = { x: x + 0.5, y: y + 0.6875, z: z + 0.5 };
  inBed.set(player.id, { player, back: { ...player.location }, lie, since: system.currentTick, head });
  player.teleport(lie, { rotation: { x: -60, y: yaw }, dimension });
  player.playAnimation(`animation.lf.sleep_${head}`, { controller: "lf_sleep", stopExpression: "!q.is_alive", blendOutTime: 0.2 });
  player.camera.fade({ fadeTime: { fadeInTime: 3, holdTime: 2.5, fadeOutTime: 1 } });
  say(player, "Sleeping...");
}

function getUp(s) {
  inBed.delete(s.player.id);
  if (!s.player.isValid) return;
  s.player.playAnimation(`animation.lf.sleep_${s.head}`, { controller: "lf_sleep", stopExpression: "true", blendOutTime: 0 });
  s.player.teleport(s.back);
}

export function tick() {
  if (!inBed.size || system.currentTick % 5) return;
  for (const s of [...inBed.values()]) {
    if (!s.player.isValid) {
      inBed.delete(s.player.id);
      continue;
    }
    // Whoever walks off, sneaks or is hurt and thrown out gets up.
    const { x, y, z } = s.player.location;
    if (s.player.isSneaking || Math.hypot(x - s.lie.x, z - s.lie.z) > 0.6 || Math.abs(y - s.lie.y) > 0.8) getUp(s);
  }
  const here = world.getAllPlayers().filter((p) => p.dimension.id === "minecraft:overworld" && p.getGameMode() !== "Spectator");
  if (!here.length || !here.every((p) => inBed.has(p.id) && system.currentTick - inBed.get(p.id).since >= LONG)) return;
  world.setAbsoluteTime((Math.floor(world.getAbsoluteTime() / DAY) + 1) * DAY);
  here[0].dimension.setWeather("Clear");
  for (const s of [...inBed.values()]) getUp(s);
}

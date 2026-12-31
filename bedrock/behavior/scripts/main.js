import { world, system, ItemStack } from "@minecraft/server";
import * as Seats from "./seats.js";
import * as Joins from "./joins.js";
import * as Lights from "./lights.js";
import * as Glow from "./glow.js";
import * as Storage from "./storage.js";
import * as Taps from "./taps.js";
import * as Tall from "./tall.js";
import * as Overlap from "./overlap.js";
import * as Cooling from "./cooling.js";
import * as Fridge from "./fridge.js";
import * as Heater from "./heater.js";
import * as Home from "./home.js";
import * as Decor from "./decor.js";
import * as Sleep from "./sleep.js";
import { read } from "./cookbook.js";

system.beforeEvents.startup.subscribe(({ blockComponentRegistry, itemComponentRegistry }) => {
  for (const part of [Seats, Joins, Lights, Glow, Storage, Taps, Tall, Fridge, Heater, Home, Decor]) part.register(blockComponentRegistry, itemComponentRegistry);
});

function every(run) {
  let told = 0;
  system.runInterval(() => {
    try {
      run();
    } catch (e) {
      if (told++ < 20) console.warn(`Living Furniture: ${e} ${e.stack}`);
    }
  }, 1);
}

world.afterEvents.worldLoad.subscribe(() => {
  Cooling.start();
  every(Cooling.tick);
  every(Seats.tick);
  every(Fridge.tickDoors);
  every(Home.tick);
  every(Sleep.tick);
  system.runInterval(Heater.saveHeaters, 200);
});
system.beforeEvents.shutdown.subscribe(() => Heater.saveHeaters());

world.afterEvents.playerInventoryItemChange.subscribe(({ player, slot, itemStack }) => Overlap.got(player, slot, itemStack));
world.afterEvents.playerSpawn.subscribe(({ player, initialSpawn }) => initialSpawn && Overlap.joined(player));
world.afterEvents.playerPlaceBlock.subscribe(({ block }) => {
  Storage.placed(block);
  Fridge.placed(block);
  Heater.placedHeater(block);
  Home.placed(block);
});
world.afterEvents.playerBreakBlock.subscribe(({ player, block, brokenBlockPermutation }) => {
  Storage.broken(player, block, brokenBlockPermutation);
  Fridge.broken(player, block, brokenBlockPermutation);
  Lights.ceilingGone(block);
  Home.broken(block, brokenBlockPermutation);
  Decor.broken(block);
  const coal = Heater.brokenHeater(block, brokenBlockPermutation);
  if (coal > 0) block.dimension.spawnItem(new ItemStack("minecraft:coal", coal), block.center());
});
world.beforeEvents.playerInteractWithBlock.subscribe((e) => {
  if (Heater.tend(e) || Home.clicked(e)) e.cancel = true;
});
world.afterEvents.playerInteractWithBlock.subscribe(({ block }) => {
  Storage.usedBlock(block);
  Fridge.usedBlock(block);
});
world.afterEvents.entityContainerOpened.subscribe(({ entity, openSource }) => {
  Storage.opened(openSource?.entity, entity);
  Fridge.touched(openSource?.entity, entity);
});
world.afterEvents.entityContainerClosed.subscribe(({ entity, closeSource }) => {
  Storage.closed(closeSource?.entity, entity);
  Fridge.left(closeSource?.entity, entity);
});
world.afterEvents.entityLoad.subscribe(({ entity }) => {
  if (!entity.isValid) return;
  Storage.loaded(entity);
  Fridge.loaded(entity);
});
world.afterEvents.entityHitEntity.subscribe(({ damagingEntity, hitEntity }) => {
  Storage.struck(damagingEntity, hitEntity);
  Fridge.struck(damagingEntity, hitEntity);
});
world.afterEvents.itemUse.subscribe(({ source, itemStack }) => itemStack?.typeId === "lf:cookbook" && read(source));

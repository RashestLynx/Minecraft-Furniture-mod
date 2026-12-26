# Living Furniture

A Minecraft mod with furniture you can craft and use: couches that join up, chairs to sit on, tables, nightstands,
lamps, chandeliers, a fridge and a freezer. For Java and Bedrock.

[![Watch the Living Furniture video](https://i.ytimg.com/vi/pxiUlsjg5RQ/maxresdefault.jpg)](https://www.youtube.com/watch?v=pxiUlsjg5RQ)

**[Watch the video on YouTube](https://www.youtube.com/watch?v=pxiUlsjg5RQ)** (0:52) · [Short](https://www.youtube.com/shorts/ZrZeYzReztI) (0:21)

![All the furniture](docs/furniture.png)

![A furnished room in the Java game](docs/room.jpg)

## Download

| | For | Direct download |
|---|---|---|
| **Java** | Minecraft Java Edition 1.21.11 with [Fabric](https://fabricmc.net/use/) and [Fabric API](https://maven.fabricmc.net/net/fabricmc/fabric-api/fabric-api/0.141.7+1.21.11/fabric-api-0.141.7+1.21.11.jar) | [living-furniture-1.3.0+mc1.21.11.jar](https://github.com/RashestLynx/Minecraft-Mods/raw/main/living-furniture/download/living-furniture-1.3.0+mc1.21.11.jar) |
| **Bedrock** | Bedrock 1.26.30 or newer | [living-furniture-1.3.0-bedrock.mcaddon](https://github.com/RashestLynx/Minecraft-Mods/raw/main/living-furniture/download/living-furniture-1.3.0-bedrock.mcaddon) |
| **Bedrock, with an old Living Seasons** (before 1.14.0) | The same, without a second fridge and freezer | [living-furniture-1.3.0-bedrock-with-living-seasons.mcaddon](https://github.com/RashestLynx/Minecraft-Mods/raw/main/living-furniture/download/living-furniture-1.3.0-bedrock-with-living-seasons.mcaddon) |

**Playing with [Living Seasons](../living-seasons/)?** All of this furniture, and more, is already in it, so don't install both.

**Java:** put the jar and Fabric API in your `mods` folder. On a server, both the server and every player need it.

**Bedrock:** open the file, then turn on **Living Furniture** under your world's Behavior Packs and **Living Furniture
Resources** under Resource Packs. No experiments needed. Back up your world first.

## What it does

- **Couches** in 16 colors. Side by side they become one long couch, of any colors. Put one in front of another, facing
  sideways, and you get a corner couch. Use a dye on a couch to recolor it.
- **Chairs, tables, coffee tables and nightstands** in all 12 kinds of wood. Tables of the same kind join into one big table.
- **Sitting:** click a chair or couch with an empty hand. Sneak to get up.
- **Nightstands** have a drawer with 27 slots.
- **Lamps and chandeliers** turn on and off with a click. Chandeliers are iron, gold or copper and hang from the ceiling.
  A chandelier lights a whole room, about 17 blocks across, but not past its walls.

  ![A room at night, lit by its chandeliers](docs/night.jpg)

- **Fridge**, two blocks tall, and **freezer**, 27 slots each. Their doors swing open and shut. Two freezers side by side make a large one with 54.

## Recipes

Everything is made at a crafting table.

| | Top row | Middle row | Bottom row | Makes |
|---|---|---|---|---|
| Couch | wool, –, wool | wool, wool, wool | planks, –, planks | 1 |
| Chair | planks, –, – | planks, planks, planks | stick, –, stick | 2 |
| Table | planks, planks, planks | stick, –, stick | stick, –, stick | 2 |
| Coffee table | planks, planks, planks | stick, –, stick | | 2 |
| Nightstand | planks, planks, planks | planks, chest, planks | stick, –, stick | 1 |
| Lamp | wool, wool, wool | wool, torch, wool | –, stick, – | 1 |
| Chandelier | –, ingot, – | torch, ingot, torch | ingot, ingot, ingot | 1 |
| Fridge | iron, iron, iron | iron, chest, iron | iron, packed ice, iron | 1 |
| Freezer | iron, blue ice, iron | blue ice, chest, blue ice | iron, iron, iron | 1 |

A couch and a dye together also make a couch of that color. Chandelier ingots are iron, gold or copper.

## With Living Seasons

The fridge and freezer come from [Living Seasons](../living-seasons/). With a version of it in
which food spoils, food keeps 12 times longer in the fridge and 30 times longer in the freezer. Without it they are
storage.

Living Seasons can have its own fridge and freezer, with the same recipes. Then only those can be crafted, and only those
are in the creative menu:

- **Java** does this by itself.
- **Bedrock** needs the download "with Living Seasons", because packs there cannot see each other. Get only one of the two
  Bedrock files. To change to the other one, first delete Living Furniture and its resources in the game's storage settings.
  With the normal file both are in the creative menu, but any fridge or freezer of this mod that you pick up turns into the
  one from Living Seasons.

Fridges and freezers of this mod that already stand in your world keep working.

## Good to know on Bedrock

- Take a fridge, freezer or nightstand down by hitting it three times. What is inside drops.
- Hoppers do not work with them.

## Build it yourself

```
cd java
./gradlew build                 # the mod, tested in a real server: java/build/libs
./gradlew runClientGameTest     # furnishes a room and takes pictures of it
```

`python3 tools/generate.py` writes all models, recipes and names for both editions from [`tools/shapes.py`](tools/shapes.py).
`python3 tools/check.py` looks for loose ends in them, `node bedrock/test/simulate.mjs` tries the Bedrock scripts, and
`python3 tools/package.py` fills [`download`](download).

This is an unofficial fan mod, not made or approved by Mojang or Microsoft.

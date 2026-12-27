# Adding or changing a building

A building is a model on the island, an entry in the catalog, and a room inside. Outdoor places (`place` in the catalog) have no room.

## 1. The model

1. Write `blender/models/<name>.py`. One unit is one tile, and the front faces -Y.
2. Build it with Blender 5.2:

   ```bash
   blender --background --factory-startup --python-exit-code 1 --python blender/build_all.py -- <name>
   ```

   Build only what you changed. Rebuilding anything else changes its file, and its looks too if a shared piece it uses has changed since. Look at it then. The exception is the penguin: always build `penguin`, `penguinFar`, `holiday/penguin` and `holiday/penguinFar` together.

3. Add it to `src/sim/catalog.ts`, and say where it stands in `src/sim/layout.ts`.

Good to know:

- A `size` in the catalog makes the building larger than its model. Penguins stay the same size, so make seats and steps that fit them after that.
- For something in the sea, the script needs that same `size` as its `SIZE`, so that it knows how high the water is.
- What penguins do outside at a place is in `src/sim/plans/`, in the coordinates of its model script.
- The unit tests check size, position and triangle count.

## 2. The room

1. Write `blender/rooms/<name>.py` and build `rooms/<name>` the same way. The script also marks where things happen.
2. Say what happens there in `src/sim/rooms.ts`: at least the `headcount` (fewest and most penguins) and the `visits` (what a guest does, in order).

Everything in `visits` needs a place marked in the script, and every marked place has to be used. A room where guests `order` also needs an `order`, the emoji of what they ask for. Doors go both ways, so list each in both rooms.

Rooms are enlarged after they are built, so that penguins look as small in them as in Club Penguin. Building a room also packs it, so that it opens in half the time.

Plants are in `blender/plants.py`, coats, hats, tills and food for shops in `goods.py`, what a café has in `cafe.py`, what one has at home in `home.py`, other clothes in `clothes.py`, things for sports in `sport.py`, and furniture and small things in `furniture.py`, `gear.py` and `decor.py`. Lamps from these shine on what is near them. Walls of ice, snow on edges, icicles and tunnels are in `ice.py`. For anything else that shines, add `m.lamp(x, y, z)` where its light comes from; `color`, `strength` and `reach` can be set. Walls stay as they are, and it costs nothing in the game.

### Ways

| In the script                 | What it is                                                                                                                                                                                                      |
| ----------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `m.aisle(...)`                | The line penguins walk along. It starts outside; its second and third points are on either side of the front door. If its first point is straight below its second, penguins come and go by a lift (`shaft.ts`) |
| `m.side_way("<name>", ...)`   | A way off that line, to places behind something                                                                                                                                                                 |
| `m.stairs("<name>", ...)`     | A way from the floor up onto a stage                                                                                                                                                                            |
| `m.lane("<name>", ...)`       | A lane of a pool, where penguins swim `lengths`                                                                                                                                                                 |
| `m.table(<radius>)`           | Something round that penguins walk around                                                                                                                                                                       |
| `m.way_to("<other room>")`    | The way to another room, which the room lists as one of its `doors`                                                                                                                                             |
| `m.rigging(...)`              | A rope ladder up a mast, one at a time: the deck, the rail, its lowest and topmost rungs, the edge of the `crowsNest` and that (`rigging.ts`)                                                                   |
| `m.ladder(before, foot, top)` | A second way in and out, up a ladder: where they step up to it, its foot, and where they are out of sight                                                                                                       |

### Places

`m.spot("<activity>")` marks a place for one penguin, such as `m.spot("eat")`. All activities are in `ACTIVITIES` in `src/sim/rooms.ts`. Some places are special (the files named here are in `src/sim/`):

| Mark                     | Who or what is there                                                                            |
| ------------------------ | ----------------------------------------------------------------------------------------------- |
| `mat`                    | Those who come in shake off the snow; beside the way in from the front door                     |
| `backDoor`               | Half of the guests come and go by a second door; out of sight behind it                         |
| `kitchen`                | Where the waiter fetches a pizza when the `cook` has none ready; out of sight behind a door     |
| `lift`                   | Where the `bellhop` takes the luggage                                                           |
| `barista`, `mixer`       | Make the coffee, and the smoothies for guests on the stools (`bar.ts`)                          |
| `fisher`                 | Comes and goes by a door behind it (`fishing.ts`)                                               |
| `operator`, `messenger`  | Notes down a call, and runs with the note to a guest at a `desk` (`office.ts`)                  |
| `boss`, `typist`, `vend` | Naps until its telephone rings; types; gets a coffee out of a machine                           |
| `petHome`                | A pet that stays there                                                                          |
| `petBouncer`             | A green pet that bounces there all the time                                                     |
| `petCannon`              | A red pet that is fired out of a cannon now and then (`cannon.ts`)                              |
| `petFloor`               | A pet that wanders about, and is for sale in a shop                                             |
| `petRacer`, `petRound`   | A pet that races, and each point of its round, in order: it hops on the floor                   |
| `petForSale`, `petCare`  | A pet for sale, and a place next to a pet's home where the `staff` brushes it                   |
| `paperBin`, `paperFeed`  | The bin of a printing press, and the press itself (`press.ts`)                                  |
| `paper`                  | A guest gets a newspaper from the `staff` at the news desk                                      |
| `editor`                 | Types pages, and takes the good ones to the press                                               |
| `tell`, `listen`         | Somebody tells a story once two sit down to listen (`story.ts`)                                 |
| `tryOn`                  | A guest changes behind the curtain of a changing room (`fittingRooms.ts`)                       |
| `treasure`               | A guest looks into a chest, which opens for that (`roomParts.ts`)                               |
| `fry`                    | A guest tosses a pancake in the pan of a stove (`stove` in `blender/home.py`)                   |
| `fridge`                 | A guest looks into a fridge, a piece of the model, which opens for that (`src/render/igloo.ts`) |
| `fly`                    | A guest flies around the tower with a jet pack (`beacon.ts`)                                    |
| `switch`                 | A guest turns the great light off for a while (`src/render/beacon.ts`)                          |
| `pianist`                | Plays the piano to the play, but not while the snowman stands still (`play.ts`)                 |
| `lights`                 | A guest works the lever for the lights of the stage (`src/render/theater.ts`)                   |
| `stoke`, `gauge`         | One shovels coal into a fire, and a friend turns the valve once it is too hot (`boilerRoom.ts`) |
| `rummage`, `oldNews`     | A guest finds an old paper in a drawer, and sits down to read it                                |
| `coach`, `surf`          | A surfing lesson, in which one after another falls off (`surfing.ts`)                           |
| `honor`                  | A guest bows before a great door, which opens for that (`src/render/dojo.ts`)                   |
| `limbo`                  | Three go under a bar that gets lower (`limbo.ts`), which the game draws between two posts       |
| `hammock`                | A guest sways in a hammock, a piece of the model (`hammocks.ts`)                                |
| `rockingHorse`           | A guest rocks on a horse, a piece of the model (`rockingHorse.ts`)                              |
| `sled`, `swimRing`       | A guest hops in over the side of a sled to try, or of a large swim ring                         |
| `treasureMap`            | Two over a map: one follows its trail, and the other one wonders                                |
| `tip`                    | A guest tips the amber it brings into a bin right before it                                     |
| `cartRide`               | A guest rides a mine cart into the mountain and back (`mineCart.ts`)                            |
| `helmet`                 | At a trough, guests put on a helmet, and put it back when they are done (`caveMine.ts`)         |
| `shovel`, `hammer`       | Digging in the earth with a tool that stands there                                              |
| `stash`                  | Whoever has dug up amber brings it to a cart, which leaves when it is full (`caveMine.ts`)      |
| `winch`                  | Takes the load on a hook up and down                                                            |
| `helm`                   | Steers a ship, whose wheel turns with its flippers (`src/render/ship.ts`)                       |
| `crowsNest`              | Looks out through a spyglass, up a rope ladder (`rigging.ts`)                                   |
| `bask`                   | Stands in the light and looks up                                                                |

`m.moving("<name>", <size>)` marks something that moves by itself, turned as the script is there (`src/render/moving.ts`):

| Name                                                           | What it is                                                                              |
| -------------------------------------------------------------- | --------------------------------------------------------------------------------------- |
| `loudspeaker`                                                  | The cone of a loudspeaker, facing up, so far from its middle to its edge                |
| `record`                                                       | A record that turns, so far from its middle to its edge                                 |
| `fire`                                                         | Flames so high                                                                          |
| `neonDancer`                                                   | The Night Club's neon penguin                                                           |
| `danceFloor`                                                   | The dance floor with its dancers, seen through the Dance Lounge's window                |
| `embers`                                                       | Coals that glow up and fade, with sparks; as wide as twice its size                     |
| `seaLife`                                                      | A crab, a fish and bubbles that pass behind three windows                               |
| `juicer`                                                       | Slices, ice and bubbles that go round in a tank of juice                                |
| `steam`                                                        | Puffs of steam that rise so high                                                        |
| `suds`                                                         | Bubbles that rise from foam and are gone before they get so high                        |
| `incense`                                                      | A glow over a bowl that changes its color, with thin smoke                              |
| `barsTeal`, `barsYellow`                                       | Bars on a screen that rise and sink, so wide in all                                     |
| `waveTeal`, `swellTeal`, `waveYellow`, `waveRed`, `blipYellow` | A line that runs across a screen, so wide                                               |
| `levelRed`, `paddles`                                          | A strip that fills more and less, and an old game with two paddles, so wide             |
| `gearsGame`, `iceGame`, `rocketGame`                           | A game that plays by itself on the screen of an arcade machine, so wide                 |
| `waterfall`                                                    | Water that runs down a wall so far                                                      |
| `snowfall`                                                     | Snowflakes that drift down from so high                                                 |
| `glitter`                                                      | Dust that sinks in a cone of light, so long up to where that comes from, along it       |
| `spout`, `trickle`                                             | A thick jet of water, or a thin one, from a mouth so high over the water it falls into  |
| `lampGlow`                                                     | The glow around a lantern, which breathes a little                                      |
| `lampFlame`                                                    | The flame of a lantern with clear glass, which breathes with its glow                   |
| `drip`                                                         | A drop that falls so far now and then, and the ring it makes                            |
| `lavaLamp`                                                     | Blobs that rise and sink in a lava lamp, so high                                        |
| `cartoon`                                                      | A penguin that slips on a television, so high; those who watch `television` laugh then  |
| `mirrorLight`                                                  | Faint spots on the floor from a ball of mirrors, at its middle; made larger by its size |

`with m.piece("<name>", x, y, z):` keeps what is made in it as a piece of its own that the game moves around that joint: see `PIECES` in `src/render/roomParts.ts`. Shapes made of `lamplight`, `lampglass` and `lampshine` shine until the game turns their lamp off with `setLamp`. A room in the open air sets `m.is_outdoors`, and `outdoors` in `src/sim/rooms.ts` says how it is looked at.

### What goes on

These options of a room in `src/sim/rooms.ts` bring its people together:

| Option          | What it does                                                                                                            |
| --------------- | ----------------------------------------------------------------------------------------------------------------------- |
| `hasWaiter`     | Guests eat and drink only after a waiter (`wait`) has served them                                                       |
| `hasConcerts`   | The musicians play songs together, and bow to those who `watch`                                                         |
| `hasLessons`    | Those who `study` do so together, with a teacher (`teach`): a `"class"` with paper planes, or a `"briefing"`            |
| `program`       | A `"play"` (`play.ts`) or a `"show"` (`show.ts`) for those who `watch`                                                  |
| `hasFourInARow` | Those at a `game` drop discs into a board (`fourInARow.ts`)                                                             |
| `hasMatches`    | Two `throw` against each other, and whoever plays at an `arcade` has a friend who cheers (`lounge.ts`)                  |
| `hasEscalators` | Where the aisle goes up or down, penguins ride an escalator. Make the aisle a ring, as each escalator goes one way only |
| `isHigh`        | The walls are high, so the view is farther off and less from above                                                      |
| `side`          | How far the room goes to the side, if something sticks out farther at its right and the view should leave that out      |
| `sellsPets`     | Whoever buys a pet leaves with it, and another one moves in (`petShop.ts`)                                              |

Anything for two, such as a chat, a board game or a duel, needs two marks that face each other or are side by side. How long it lasts, and how long the first one waits, is in `MEETINGS` in `src/sim/company.ts`.

## 3. Christmas

Every building, outdoor place and room needs Christmas decorations; the unit tests check that.

- `blender/holiday/<name>.py` builds the decorations of a building, and `blender/holiday/rooms/<name>.py` those of its room, in the same coordinates as the model. Build them as `holiday/<name>` and `holiday/rooms/<name>`.
- Wreaths, strings of lights and other shared pieces are in `blender/holiday/kit.py`.
- What stands on the island only at Christmas has an ordinary model and catalog entry, and its place is in `AT_CHRISTMAS` in `src/sim/layout.ts`.

## Where to look in the code

| File                 | What it does                                    |
| -------------------- | ----------------------------------------------- |
| `src/main.ts`        | Connects the parts                              |
| `src/life.ts`        | Runs the penguins and the snow on the island    |
| `src/inside.ts`      | Shows the rooms                                 |
| `src/sim/layout.ts`  | Everything that stands on the island, and where |
| `src/sim/catalog.ts` | Every kind of thing there, and how large it is  |

Models are stored in plain git, not Git LFS: they are small, and GitHub Pages can't serve files from LFS.

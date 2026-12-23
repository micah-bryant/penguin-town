# Penguin Town

A small browser game: a snowy penguin island to look around in, with a room inside every building.

**Play:** https://micah-bryant.github.io/penguin-town/

![A snowy island full of small shops, with penguins walking between them](docs/screenshot.jpg)

- Drag to look around the island, and scroll or pinch to come closer.
- Everything stands about where it did in the original game, grouped as it was: the Town, the Plaza and the other areas each round their own open ground, with ways of trodden snow between them.
- Watch the penguins stroll, dance and throw snowballs outside. One in fifty is walking a fluffy pet.
- Penguins go out to the places they went to in the original game: a snowball fight at the Snow Forts, skateboarding in the Skate Park's half-pipe, sitting around the Cove's campfire or surfing there, sitting on the end of the Dock's pier or going out in its speedboat with one on a tube behind it, playing with pets in the Pet Park, playing hockey at the Ice Rink and riding the chairlift up Sled Mountain to slide down on a tube. Those on the Iceberg stay and dance.
- In between, they slide down banks of snow on their bellies, swim, fish, make snow angels and snowmen, balance along a log, go into the cave and pop up out of a manhole. They play volleyball, do the wave in the stands, queue for snacks, toast marshmallows, read, nap, dig, wash, and follow a guide with a flag on a tour round the whole island.
- Click or tap a building to go inside, or pick one from the **Buildings** list at the top left, and watch penguins order pizza and have it brought to their table, see coffee made and smoothies mixed in the Coffee Shop, dance, play in the Lighthouse band, duel with cards in the Dojo, have a lesson at the School, watch a play at the Theater or a fashion show at the Gift Shop, exercise at the Spa, have a party in the Igloo, pet the pets in the Hotel, where a bellhop pushes the luggage, ride the escalators of the Mall, try on hats and carry their shopping home, or throw snowballs at targets in the Dance Lounge, red against blue. In the Ski Lodge they shake off the snow on the mat, toast marshmallows by the fire and play four in a row, and somebody comes in now and then to show a fish. In the Sport Shop they shoot hoops, race on the bikes, steer a sled, and try on clothes behind the curtains, which they keep on when they leave. The Pet Shop is full of pets that hop, wander, race through a tube and play with a toy that goes with their color, from a beach ball to a cannon, and guests throw a ball for one of them. The keeper brushes them now and then, and whoever buys one is joined by it at the counter and walks out with it, until another one moves in.
- Inside, tap a door, stairs or ladder to go through it. Games are played from their buttons at the top, or by tapping the game itself in the room, such as its table or machine. Some buildings have more inside: climb to the top of the Lighthouse, the Book Room above the Coffee Shop, the attic of the Ski Lodge and the lounge above the Night Club, or take the Hotel's lift to its spa and rooftop pool. The mine, the Night Club, the Phone Office and the manhole in the Plaza are hiding something too.
- Two players can share a device, or play on two phones on the same Wi-Fi, for a table game: **Chess** or **Checkers** in the Coffee Shop, **Mancala** in the Book Room above it, or **Frosty Four** in the Ski Lodge.
- The Dance Lounge above the Night Club has four arcade machines: **Snow Invaders**, **Star Run**, **Cold Feet** and **Nuts & Gears**. The rules of Snow Invaders follow Dave Kerr's [Space Invaders](https://github.com/dwmkerr/spaceinvaders) (MIT license).
- Two more machines play like the original's Bean Counters and Ice Fishing: **Coffee Catch** in the Coffee Shop and **Fishing Hole** in the Ski Lodge.
- The boiler in the Boiler Room, below the Night Club, has **A Dark Room**, the text adventure by Michael Townsend and Doublespeak Games ([source](https://github.com/doublespeakgames/adarkroom), Mozilla Public License 2.0). Its files in `public/a-dark-room` are its own, unchanged, apart from Penguin Town's `index.html` and `penguin-town.js`, which load them without anything from other sites and keep its saves in your browser. It plays best on a wide screen, or a phone held sideways.
- It works with a mouse, by touch or with the keyboard. The arrow keys move the view, and `Esc` leaves a room.
- **Christmas**, from 1 to 30 December: every building, place and room is decorated as in the original's Christmas parties, a giant snowman stands in the Ski Village and, in the forest, a log cabin with an armchair by the fire, every penguin wears a Santa hat, and one in fifty is Santa himself, with his suit and sack. Christmas songs play everywhere, calm ones in the Coffee Shop and the Book Room above it, and wait while A Dark Room is open. **Mute music** and a volume slider are at the top. The songs are played by Kevin MacLeod ([incompetech.com](https://incompetech.com)), from Wikimedia Commons, under Creative Commons Attribution licenses: each song's license and source are listed in **Buildings > Christmas music**. Add `?christmas=on` or `?christmas=off` to the address to see the island with or without it on any day.

There is no server. Your browser only keeps how loud the music is, whether it is muted, and your game of A Dark Room.

I built this purely for my own entertainment. It is a fan project, not for profit and not connected to Disney or Club Penguin. All models are made from scratch, and no original files are included.

## Development

Everything except Blender runs in a container, so Docker is all you need unless you change the models.

```bash
scripts/box.sh --net npm ci                        # install packages
scripts/box.sh --port 5173 npm run dev -- --host   # play at http://localhost:5173/penguin-town/
scripts/check-all.sh                               # lint, format, types, unit tests, build, browser tests
scripts/box.sh npm run format                      # format the TypeScript
scripts/python.sh --fix                            # lint and format the Blender scripts
```

Add `?stats` to the address to see frame rate and draw calls.

`scripts/box.sh --phone npm run phone` measures the built game as an ordinary phone would find it: on a slower
processor, a slow mobile network and with less memory. It prints how long it takes to start, and what each picture
costs beside what is healthy. A container has no graphics chip, so only a real phone shows how smooth it is.

On GitHub, each change runs only the browser tests it can affect, split over four machines; `scripts/pickTests.ts`
decides which. A change to something every part of the game uses runs them all, and so does a weekly run.

| Folder                      | What is in it                                                                                                                             |
| --------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------- |
| `src/sim/`                  | The rules: the town, its coast, rooms, games. No drawing, no page code, though `town.ts` asks `src/christmas.ts` whether it is Christmas. |
| `src/render/`               | Everything drawn with Three.js.                                                                                                           |
| `src/ui/`                   | Panels and buttons, in plain DOM.                                                                                                         |
| `src/models/`               | The finished models, made by the scripts below.                                                                                           |
| `src/pair/`                 | Two phones on the same Wi-Fi finding each other, and the moves they send.                                                                 |
| `blender/`                  | Python scripts that build the models.                                                                                                     |
| `tests/unit/`, `tests/e2e/` | Tests of the rules, and tests in a real browser.                                                                                          |

`src/main.ts` connects the parts, `src/life.ts` runs the penguins and the snow, and `src/inside.ts` shows the rooms. `src/sim/layout.ts` lists everything that stands on the island: where, and which way it faces. `src/sim/catalog.ts` says how large each kind of thing is there beside its model, so that it is as large beside a penguin as in the original.

The models are small (about 1 MB at most), so they are stored in plain git. Rooms are packed (`scripts/pack.ts`), so that they open in half the time: building one does so by itself, and `scripts/box.sh npm run pack:rooms` packs any that aren't. Git LFS is meant for much larger files, and GitHub Pages can't serve files stored with it.

### Adding or changing a building

1. Write `blender/models/<name>.py`. One unit is one tile, and the front faces -Y.
2. Build just that model with Blender 5.2, since rebuilding others changes their files without changing how they look (but `penguin`, `penguinFar`, `holiday/penguin` and `holiday/penguinFar` go together):
   `blender --background --factory-startup --python-exit-code 1 --python blender/build_all.py -- <name>`
3. Add its entry to `src/sim/catalog.ts`, with a `size` if it should stand larger than its model, and say where it stands in `src/sim/layout.ts`. Its ground and what penguins do there grow along with it, but penguins don't: seats and steps in the model have to suit them at that size. A script of something in the sea has the same number as its `SIZE`, to know how high the water is. The unit tests check its size, position and triangle count.
4. Write its room, `blender/rooms/<name>.py`, build `rooms/<name>` the same way, and add what happens there to `src/sim/rooms.ts`. `headcount` there says how many penguins are in the room, at least and at most. `m.spot("eat")` marks a place where a penguin can eat, `m.spot("petHome")` where a pet lives, `m.spot("petFloor")` where one lives that wanders about, `m.spot("petRacer")` where one lives that races, and each `m.spot("petRound")` a point of the round for that, in order. With `sellsPets` (`src/sim/petShop.ts`), those that live at a `m.spot("petForSale")` or `m.spot("petFloor")` are for sale, and `m.spot("petCare")` is where one that lives next to it stands to be brushed by the `staff`. `m.aisle(...)` is the line penguins walk along, starting outside the door, and `m.stairs("<name>", ...)` a way from the floor up onto a stage. `m.side_way("<name>", ...)` leads off that line to places behind something. `m.lane("<name>", ...)` is a lane of a pool, where penguins swim `lengths`. `m.table(<radius>)` marks something round that penguins walk around. With `hasConcerts`, those who make music in the room play songs together and bow to those who `watch`. With `hasLessons`, those who `study` do so together, with somebody who `teach`es: in a `"class"`, where paper planes fly, or a `"briefing"`. With a `program`, a `"play"` (`src/sim/play.ts`) or a `"show"` (`src/sim/show.ts`) goes on for those who `watch`. `m.spot("lift")` is where the `bellhop` of a room takes the luggage. `m.spot("mat")`, beside the way in from the front door, is where those who come in shake off the snow. A `fisher` comes and goes by a door behind it (`src/sim/fishing.ts`). With `hasFourInARow` (`src/sim/fourInARow.ts`), those at a `game` drop discs into a board. With `hasEscalators`, an aisle that ends in a ring goes up and down it one way only, and penguins ride there. With `hasMatches`, two who `throw` do so against each other, and whoever plays at an `arcade` machine has a friend beside it who `cheerOn`s (`src/sim/lounge.ts`). With `hasWaiter`, guests `eat` and `drink` once somebody who `wait`s has brought them that. A `barista` makes the coffee, and a `mixer` the `smoothie`s of those on the stools (`src/sim/bar.ts`). A room that leads to others lists them as `doors` there, and `m.way_to("<other room>")` marks each. Outdoor places (`place` in the catalog) have no room. What takes two or more, there or in a room, from a chat to a snowball fight, is in one table, `MEETINGS` in `src/sim/company.ts`: how long it lasts, how whoever comes first waits, and how eagerly others are called. In the Sport Shop, two marks each for `hoops` (`src/sim/hoops.ts`), to `change` clothes (`src/sim/fittingRooms.ts`) and to `ride` side by side are such pairs. What penguins do outside at a place or building, as at the Snow Forts or on the Ice Rink, is in `src/sim/plans/`, written in the coordinates of its model script, with a `headcount` of its own where there is much to do. Rooms are enlarged after they are built, so that penguins look as small in them as in the original.
5. For Christmas, `blender/holiday/<name>.py` (and `blender/holiday/rooms/<name>.py` for its room) builds the decorations, in the same coordinates as the model; the shared pieces, such as wreaths and strings of lights, are in `blender/holiday/kit.py`. Build it as `holiday/<name>`. At Christmas the game adds it to the model it decorates. What stands on the island only at Christmas has an ordinary model and catalog entry, and its place is in `AT_CHRISTMAS` in `src/sim/layout.ts`.

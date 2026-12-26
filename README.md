# Penguin Town

A snowy penguin island in your browser. Look around, watch the penguins, and step inside every building.

**[Play it here](https://micah-bryant.github.io/penguin-town/)**, on a computer or a phone.

![A snowy island full of small shops, with penguins walking between them](docs/screenshot.jpg)

## What you can do

- **Look around.** Drag to move, scroll or pinch to zoom. The arrow keys also move the view.
- **Watch the penguins.** They throw snowballs, surf, play hockey, ride the chairlift and slide back down. Some have a fluffy pet with them.
- **Go inside.** Tap a building, or pick one from **Buildings**. Guests order pizza, dance, watch a play or toast marshmallows by the fire.
- **Explore.** Doors and stairs lead to more rooms, and a few places are hiding something.
- **Play a game.** Tap a game in a room, or its button at the top.

![The Ski Lodge: penguins by the fire, at the games on the rug, and at the desk](docs/ski-lodge.jpg)

## Games

| Where                              | For two players | For one player                                        |
| ---------------------------------- | --------------- | ----------------------------------------------------- |
| Coffee Shop                        | Chess, Checkers | Coffee Catch                                          |
| Book Room, above the Coffee Shop   | Mancala         |                                                       |
| Ski Lodge                          | Frosty Four     | Fishing Hole                                          |
| Dance Lounge, above the Night Club |                 | Snow Invaders, Star Run, Cold Feet, Nuts & Gears      |
| Boiler Room, below the Night Club  |                 | A Dark Room, a text adventure (best on a wide screen) |

Two players share one device, or use two phones on the same Wi-Fi: scan the code on the first with the second, and press Play.

## Christmas

From 1 to 30 December the whole island is decorated, everybody wears a Santa hat, and Christmas songs play. To see it on any other day, add [`?christmas=on`](https://micah-bryant.github.io/penguin-town/?christmas=on) to the address. `?christmas=off` turns it off.

## Good to know

I built this purely for my own entertainment. It is a fan project, not for profit, and not connected to Disney or Club Penguin. All models are made from scratch, and no original files are included.

There is no tracking, and no server runs the game. Only when you invite or join another phone, a small mailbox at Cloudflare passes on one locked message, which it can't read and doesn't keep. Like any website, Cloudflare sees your internet address. Your browser keeps your music settings, your game of A Dark Room, and copies of the models so that they load quickly.

**Credits**

- **A Dark Room** is by Michael Townsend and Doublespeak Games ([source](https://github.com/doublespeakgames/adarkroom), [Mozilla Public License 2.0](public/a-dark-room/LICENSE.md)). Its files in `public/a-dark-room` are unchanged, except `index.html` and `penguin-town.js`, which load it here.
- **Snow Invaders** follows the rules of Dave Kerr's [Space Invaders](https://github.com/dwmkerr/spaceinvaders) (MIT license).
- **The Christmas songs** are played by Kevin MacLeod ([incompetech.com](https://incompetech.com)), under Creative Commons Attribution licenses. Each song's license and source are listed in the game under **Buildings > Christmas music**.

## Development

You only need Docker, plus Blender 5.2 if you want to change the models.

```bash
scripts/box.sh --net npm ci                        # install packages
scripts/box.sh --port 5173 npm run dev -- --host   # play at http://localhost:5173/penguin-town/
scripts/check-all.sh                               # run every check and test
```

| Folder        | What is in it                                              |
| ------------- | ---------------------------------------------------------- |
| `src/sim/`    | What happens: the town, the rooms, the penguins, the games |
| `src/render/` | What you see, drawn with Three.js                          |
| `src/ui/`     | Panels, buttons and the games' screens                     |
| `src/pair/`   | How two phones find each other and play together           |
| `src/models/` | The finished 3D models                                     |
| `blender/`    | The Python scripts that build those models                 |
| `mailbox/`    | The mailbox that helps two phones find each other          |
| `tests/`      | Unit tests, and tests in a real browser                    |

More for developers:

- [Adding or changing a building](docs/buildings.md)
- [Tests, speed and releases](docs/testing.md)

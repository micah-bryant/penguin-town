import {
  bagsFor,
  CATCH_HEIGHT,
  CoffeeCatch,
  HEIGHT,
  PLATFORM_EDGE,
  placeOf,
  type Thrown,
  TRUCK_EDGE,
  WIDTH,
} from "../sim/coffeeCatch"
import { createArcadeMachine } from "./arcade"
import { drawBox, drawSprite, type Sprite } from "./pixels"

const FLOOR = 62
const PENGUIN: Sprite = [
  "..kkkkk..",
  ".kkkkkkk.",
  ".kwkkkwk.",
  ".kkoookk.",
  "kkkwwwkkk",
  "kkwwwwwkk",
  "kkwwwwwkk",
  ".kwwwwwk.",
  "..wwwww..",
  ".oo...oo.",
]
const LIFE: Sprite = ["..kkk..", ".kkkkk.", ".kwkwk.", "yykoky.", "ykwwwky", "yywwwyy", "..o.o.."]
const BAG: Sprite = ["..bb..", ".bbbb.", "bbcbbb", "bbbbcb", "bbbbbb", ".bbbb."]
const THINGS: Record<Thrown, { sprite: Sprite; colors: Record<string, string>; width: number; height: number }> = {
  bag: { sprite: BAG, colors: { b: "#b9824a", c: "#6b3f1d" }, width: 7, height: 6 },
  anvil: { sprite: ["aaaaaa", ".aaaa.", "..aa..", ".aaaa.", "aaaaaa"], colors: { a: "#4c535e" }, width: 7, height: 5 },
  fish: {
    sprite: ["..ff..f", ".fffff.", "fkffff.", ".fffff.", "..ff..f"],
    colors: { f: "#ffb02e", k: "#222" },
    width: 7,
    height: 5,
  },
  pot: {
    sprite: ["g.g.g", ".ggg.", "ppppp", ".ppp.", ".ppp."],
    colors: { g: "#58c15c", p: "#c8653a" },
    width: 5,
    height: 6,
  },
  life: { sprite: LIFE, colors: { k: "#2b5fc7", w: "#ffffff", o: "#ff9a2e", y: "#ffe14d" }, width: 7, height: 7 },
}
const BAG_HEIGHT = 3.6

/** Returns a function that opens the machine. */
export const createCoffeeCatch = () =>
  createArcadeMachine({
    game: "coffeeCatch",
    help: "Move the mouse, a finger or the arrow keys to walk. Catch the bags of coffee, five at most, and at the platform on the left click, tap or press the space bar to drop each one off. Dodge everything else!",
    width: WIDTH,
    height: HEIGHT,
    touchKeys: {}, // played with the mouse or a finger, as in the original
    begin: () => new CoffeeCatch(),
    describe: ({ lives, delivered, level }) => `Lives ${lives} · Bags ${delivered} of ${bagsFor(level)}`,
    praise: ({ hasWon }) => (hasWon ? "Every truck is empty. Well done!" : undefined),
    onTap: (game) => game.dropOff(),
    onPoint: (game, x) => game.aim(x),
    draw(context, game) {
      drawBox(context, "#f1d9b5", { x: WIDTH / 2, y: HEIGHT / 2, width: WIDTH, height: HEIGHT })
      drawBox(context, "#8a5a33", { x: WIDTH / 2, y: (FLOOR + HEIGHT) / 2, width: WIDTH, height: HEIGHT - FLOOR })
      // The platform, with the bags delivered so far as a pile.
      drawBox(context, "#5f7a8c", { x: PLATFORM_EDGE / 2 - 1, y: FLOOR - 6, width: PLATFORM_EDGE - 2, height: 12 })
      const pile = Math.ceil((8 * game.delivered) / bagsFor(game.level))
      for (let i = 0; i < pile; i++)
        drawSprite(context, BAG, THINGS.bag.colors, {
          x: 3 + (i % 3) * 3.5,
          y: FLOOR - 15 - Math.floor(i / 3) * 3.5,
          width: 4.5,
          height: 3.8,
        })
      // The truck.
      drawBox(context, "#d8433a", {
        x: (TRUCK_EDGE + 4 + WIDTH) / 2,
        y: FLOOR - 16,
        width: WIDTH - TRUCK_EDGE - 4,
        height: 28,
      })
      drawBox(context, "#3c2a20", {
        x: (TRUCK_EDGE + 4 + WIDTH) / 2,
        y: FLOOR - 20,
        width: WIDTH - TRUCK_EDGE - 8,
        height: 14,
      })
      const load = Math.ceil(8 - (8 * game.delivered) / bagsFor(game.level))
      for (let i = 0; i < load; i++)
        drawSprite(context, BAG, THINGS.bag.colors, {
          x: TRUCK_EDGE + 6 + (i % 2) * 4,
          y: FLOOR - 13 - Math.floor(i / 2) * 3,
          width: 4.5,
          height: 3.8,
        })
      for (const wheel of [TRUCK_EDGE + 8, WIDTH - 4])
        drawBox(context, "#222", { x: wheel, y: FLOOR - 1, width: 5, height: 4 })
      // The penguin, and the bags it carries.
      drawSprite(
        context,
        PENGUIN,
        { k: "#2b5fc7", w: "#ffffff", o: "#ff9a2e" },
        { x: game.x, y: FLOOR - 6, width: 10, height: 12 },
      )
      for (let i = 0; i < game.carried; i++)
        drawSprite(context, BAG, THINGS.bag.colors, {
          x: game.x,
          y: CATCH_HEIGHT - 1 - i * BAG_HEIGHT,
          width: 7,
          height: 4.4,
        })
      for (const flight of game.flights) {
        const { sprite, colors, width, height } = THINGS[flight.kind]
        drawSprite(context, sprite, colors, { ...placeOf(flight), width, height })
      }
    },
  })

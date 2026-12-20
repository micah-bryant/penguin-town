import { ColdFeet } from "../sim/coldFeet"
import { COLD_FEET_LEVELS } from "../sim/coldFeetLevels"
import { createArcadeMachine } from "./arcade"
import { drawBox, drawDisc, drawSprite, type Sprite } from "./pixels"

const WIDTH = Math.max(...COLD_FEET_LEVELS.map((rows) => rows[0]!.length))
const HEIGHT = Math.max(...COLD_FEET_LEVELS.map((rows) => rows.length))

const WALL = "#2b3f6b"
const ICE = "#bfe8fa"
const TILE_COLORS = { "#": WALL, ".": ICE, o: "#ffffff", k: ICE, L: "#c98a2b", E: "#e0403a", "~": "#2f7fd0" }

const PET: Sprite = [
  "...r..r..",
  "..ryrryr.",
  "..ryyyyr.",
  "..kkkkk..",
  ".kkkkkkk.",
  ".kwkkkwk.",
  ".kkkkkkk.",
  "..kkkkk..",
]
const PET_COLORS = { r: "#ff5a2e", y: "#ffd65c", k: "#2a2433", w: "#ffffff" }
const KEY: Sprite = ["yyy....", "y.yyyyy", "yyy.y.y"]

/** Returns a function that opens the machine. */
export const createColdFeet = () =>
  createArcadeMachine({
    game: "coldFeet",
    help: "Reach the red exit, and melt all the ice for a bonus. White ice holds twice, and a key opens a lock. The space bar or ● starts the level again.",
    width: WIDTH,
    height: HEIGHT,
    touchKeys: { left: "Left", up: "Up", down: "Down", right: "Right", fire: "Start the level again" },
    begin: () => new ColdFeet(),
    describe: ({ keys }) => (keys > 0 ? "You have a key" : ""),
    praise: ({ isOver, isStuck, score }) =>
      isOver
        ? `You made it through every level with ${score} points!`
        : isStuck
          ? "Stuck! Start the level again."
          : undefined,
    draw(context, { tiles, at }) {
      drawBox(context, WALL, { x: WIDTH / 2, y: HEIGHT / 2, width: WIDTH, height: HEIGHT })
      const [wide, high] = [tiles[0]!.length, tiles.length]
      const zoom = Math.min(WIDTH / wide, HEIGHT / high) // small levels fill the screen as well
      context.translate(WIDTH / 2, HEIGHT / 2)
      context.scale(zoom, zoom)
      context.translate((1 - wide) / 2, (1 - high) / 2)
      for (const [y, row] of tiles.entries())
        for (const [x, tile] of row.entries()) {
          const size = tile === "#" ? 1.02 : 0.94
          drawBox(context, TILE_COLORS[tile], { x, y, width: size, height: size })
          if (tile === "k") drawSprite(context, KEY, { y: "#c98a2b" }, { x, y, width: 0.7, height: 0.3 })
          if (tile === "L") drawDisc(context, "#3d2408", x, y, 0.16)
          if (tile === "E") drawBox(context, "#ffd0cc", { x, y, width: 0.4, height: 0.4 })
        }
      drawSprite(context, PET, PET_COLORS, { ...at, width: 0.9, height: 0.85 })
    },
  })

import { COLUMNS, NutsAndGears, ROWS } from "../sim/nutsAndGears"
import { createArcadeMachine } from "./arcade"
import { drawBox, drawDisc } from "./pixels"

/** Rows above the piles, for the number to make. */
const HEAD = 1.6
const HEIGHT = ROWS + HEAD

const COLORS = ["#7fd0f0", "#8fdc8a", "#ffd65c", "#ffab5c", "#f58fb0", "#b49bff"]

/** Where the nuts sit on a part, as shares of it: like the dots of a die. */
const PLACES: readonly (readonly (readonly [number, number])[])[] = [
  [[0, 0]],
  [
    [-0.2, -0.2],
    [0.2, 0.2],
  ],
  [
    [-0.24, -0.24],
    [0, 0],
    [0.24, 0.24],
  ],
  [
    [-0.2, -0.2],
    [0.2, -0.2],
    [-0.2, 0.2],
    [0.2, 0.2],
  ],
  [
    [-0.24, -0.24],
    [0.24, -0.24],
    [0, 0],
    [-0.24, 0.24],
    [0.24, 0.24],
  ],
  [
    [-0.2, -0.26],
    [0.2, -0.26],
    [-0.2, 0],
    [0.2, 0],
    [-0.2, 0.26],
    [0.2, 0.26],
  ],
]

/** Returns a function that opens the machine. */
export const createNutsAndGears = () =>
  createArcadeMachine({
    game: "nutsAndGears",
    help: "Tap parts whose nuts add up to the number at the top, and clear the board. Too many or too slow, and more parts come.",
    width: COLUMNS,
    height: HEIGHT,
    touchKeys: {},
    begin: () => new NutsAndGears(),
    describe: ({ sum, target }) => `${sum} of ${target}`,
    onTap: (game, x, y) => game.pick({ column: Math.floor(x), row: ROWS - 1 - Math.floor(y - HEAD) }),
    draw(context, { piles, target, sum, timeLeft, cursor }) {
      drawBox(context, "#2a3350", { x: COLUMNS / 2, y: HEIGHT / 2, width: COLUMNS, height: HEIGHT })
      drawBox(context, "#17203a", { x: COLUMNS / 2, y: HEAD / 2, width: COLUMNS, height: HEAD })
      context.fillStyle = "#ffffff"
      context.font = "bold 0.9px sans-serif"
      context.textAlign = "center"
      context.textBaseline = "middle"
      context.fillText(`${sum} of ${target}`, COLUMNS / 2, HEAD / 2 - 0.1)
      drawBox(context, "#ff9a2e", { x: COLUMNS / 2, y: HEAD - 0.1, width: COLUMNS * timeLeft, height: 0.2 })
      for (const [column, pile] of piles.entries())
        for (const [row, { nuts, isPicked }] of pile.entries()) {
          const [x, y] = [column + 0.5, HEIGHT - row - 0.5]
          if (isPicked) drawBox(context, "#ffffff", { x, y, width: 0.98, height: 0.98 })
          drawBox(context, COLORS[nuts - 1]!, { x, y, width: 0.84, height: 0.84 })
          for (const [right, down] of PLACES[nuts - 1]!) {
            drawDisc(context, "#2a3350", x + right, y + down, 0.1)
            drawDisc(context, "#dfe8f5", x + right, y + down, 0.045)
          }
        }
      context.strokeStyle = "#ffffff"
      context.lineWidth = 0.06
      context.strokeRect(cursor.column + 0.04, HEIGHT - cursor.row - 0.96, 0.92, 0.92)
    },
  })

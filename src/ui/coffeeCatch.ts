import {
  bagsFor,
  CHANGE,
  CoffeeCatch,
  DAZED,
  FLOOR,
  type Flight,
  HEIGHT,
  LYING,
  lyingFor,
  placeOf,
  type Thrown,
  WIDTH,
} from "../sim/coffeeCatch"
import { createArcadeMachine } from "./arcade"
import { at, downward, drawFish, drawPenguin, larger, line, ORANGE, oval, shape, star, text } from "./cartoon"

type Context = CanvasRenderingContext2D

const BLUE = "#2b5fc7"
/** The platform where bags are dropped off: its top, and how far it reaches. */
const PLATFORM = { top: 46.6, right: 19 }
/** The truck's side that faces the penguin. */
const TRUCK = { left: 82.6, top: 9, bottom: 52 }
/** The coffee bean on the truck's side, and its back wheel: their middles. */
const EMBLEM = { x: TRUCK.left + 11, y: 24 }
const WHEEL = { x: WIDTH - 6, y: TRUCK.bottom + 2 }
/** How far to the right the trucks drive off while they change. */
const DRIVE_OFF = 40
/** How high above the penguin's feet the first sack sits on its head, and how much higher each next one is. */
const HEAD = 13.5
const BAG_HEIGHT = 2.2
/** How much higher each sack is on the platform's pile, which shows this many at most. */
const PILE_HEIGHT = 1.6
const MOST_PILED = 18
/** Seconds the CRASH burst shows after a hit. */
const CRASH_SHOWS = 1
/** The big count, one a second, runs down from this to 1 over the last seconds before the flattened penguin is up. */
const COUNT_FROM = 3
/** Narrow, tall lettering for the scores along the top, as in the original. */
const SCORE_FONT = 'bold 4.3px "Arial Narrow", Impact, sans-serif'

/** A flat sack of coffee beans, with its middle at the origin. */
function drawBag(context: Context) {
  shape(context, "#c98f55", () => {
    context.moveTo(-7, 1)
    context.bezierCurveTo(-6.6, -1.4, -3, -2, 0, -1.9)
    context.bezierCurveTo(3, -2, 6.6, -1.4, 7, 1)
    context.bezierCurveTo(4, 1.8, -4, 1.8, -7, 1)
  })
  oval(context, "#f2d3a4", 0.4, -0.3, 1.7, 1, 0.18)
  oval(context, "#6b3f1d", 0.4, -0.3, 0.5, 0.65, 0)
}

/** A bag that burst on the ground, beans and all. */
function drawSpilled(context: Context) {
  shape(context, "#c98f55", () => {
    context.moveTo(-7, 0)
    context.quadraticCurveTo(-4, -3, 0, -2)
    context.quadraticCurveTo(4.2, -3.2, 7, 0)
    context.closePath()
  })
  for (const [x, y] of [
    [-8.2, -0.3],
    [-6.6, -0.2],
    [7.8, -0.4],
    [6.2, -0.2],
    [1.6, -0.2],
  ] as const)
    oval(context, "#5a3315", x, y, 0.6, 0.4, 0)
}

function drawAnvil(context: Context) {
  larger(context, 1.3, () => {
    shape(context, "#3c4047", () => {
      context.moveTo(-5, -2.4)
      context.lineTo(4, -2.4)
      context.quadraticCurveTo(5.4, -2.2, 5.6, -1)
      context.quadraticCurveTo(3, -0.8, 2, 0)
      context.lineTo(2.6, 2.4)
      context.lineTo(-2.6, 2.4)
      context.lineTo(-2, 0)
      context.quadraticCurveTo(-3.6, -0.8, -5, -2.4)
    })
    line(
      context,
      [
        [-4, -1.8],
        [3.6, -1.8],
      ],
      0.25,
      "#6c727b",
    )
  })
}

/** A pink vase of flowers. */
function drawPot(context: Context) {
  for (const [x, color] of [
    [-1.4, "#fff5a8"],
    [0, "#ffffff"],
    [1.4, "#fff5a8"],
  ] as const) {
    line(
      context,
      [
        [x * 0.4, -2],
        [x, -4.6],
      ],
      0.3,
      "#4fae4a",
    )
    oval(context, color, x, -5, 0.9, 0.9, 0.2)
  }
  shape(context, "#f07ab8", () => {
    context.moveTo(-0.9, -2.4)
    context.lineTo(0.9, -2.4)
    context.quadraticCurveTo(0.6, -1.2, 1.8, 0.4)
    context.quadraticCurveTo(1.8, 2.6, 0, 2.6)
    context.quadraticCurveTo(-1.8, 2.6, -1.8, 0.4)
    context.quadraticCurveTo(-0.6, -1.2, -0.9, -2.4)
  })
}

/** An extra life: a penguin in a yellow star. */
function drawLife(context: Context) {
  star(context, "#ffe14d", 5, 6, 2.6)
  at(context, 0, 3, () => drawPenguin(context, { color: "#3fa34d", size: 6 })) // not the player's own color
}

/** A flower pot that broke on the ground. */
function drawBroken(context: Context) {
  for (const [x, turn] of [
    [-2.6, -0.5],
    [0, 0.2],
    [2.4, 0.7],
  ] as const)
    at(
      context,
      x,
      0,
      () =>
        shape(context, "#f07ab8", () => {
          context.moveTo(-1.2, 0.8)
          context.lineTo(-0.6, -1)
          context.lineTo(1, -0.6)
          context.lineTo(1.2, 0.8)
          context.closePath()
        }),
      turn,
    )
  oval(context, "#ffffff", 4.6, 0.2, 0.9, 0.9, 0.2)
}

/** The yellow burst of a crash, with its word. */
function drawCrash(context: Context) {
  star(context, "#ffe14d", 8, 8, 4.5, 1.4)
  text(context, "CRASH", 0, 0.3, { font: "italic bold 3.4px sans-serif", fill: "#d9342b" })
}

const DRAW: Record<Thrown, (context: Context) => void> = {
  bag: drawBag,
  anvil: drawAnvil,
  fish: (context) => drawFish(context, 12),
  pot: drawPot,
  life: drawLife,
}

/** The sky, the snow behind, the building with its platform, and the ground. */
function drawScene(context: Context) {
  context.fillStyle = downward(context, 0, 44, ["#5d84bf", "#9fbce3", "#cfe0f2"])
  context.fillRect(0, 0, WIDTH, HEIGHT)
  shape(context, "#f4f8fc", () => {
    context.moveTo(0, 38)
    for (const [x, y] of [
      [20, 31],
      [40, 35],
      [58, 30],
      [76, 34],
      [WIDTH, 29],
    ] as const)
      context.quadraticCurveTo(x - 8, y - 3, x, y)
    context.lineTo(WIDTH, 50)
    context.lineTo(0, 50)
  })
  for (const [x, size] of [
    [34, 1.1],
    [43, 1.4],
  ] as const)
    at(context, x, 41, () =>
      larger(context, size, () => {
        for (const [y, half] of [
          [-4, 4.4],
          [-8, 3.6],
          [-12, 2.6],
        ] as const)
          shape(context, "#f7fbff", () => {
            context.moveTo(0, y - 4.6)
            context.lineTo(half, y)
            context.quadraticCurveTo(0, y - 1, -half, y)
            context.closePath()
          })
        line(
          context,
          [
            [-2.5, -5],
            [0, -5.6],
            [2.5, -5],
          ],
          0.3,
          "#5fa79d",
        )
      }),
    )
  // The ground in front, where things fall.
  shape(context, "#eaf6fb", () => {
    context.moveTo(0, 54)
    context.quadraticCurveTo(50, 53, WIDTH, 56)
    context.lineTo(WIDTH, HEIGHT)
    context.lineTo(0, HEIGHT)
  })
  // The building behind the platform, and the platform.
  shape(context, "#e9e1c4", () => context.rect(-1, -1, 13, PLATFORM.top - 2))
  shape(context, "#ddd2ae", () => context.rect(11, 6, 16, PLATFORM.top - 8))
  for (let y = 10; y < PLATFORM.top - 6; y += 4)
    line(
      context,
      [
        [1.5, y],
        [9.5, y],
      ],
      0.2,
      "#c9bd96",
    )
  shape(context, "#ffffff", () => context.rect(10.5, 5, 17, 1.8))
  shape(context, "#e48f8d", () => context.rect(-1, PLATFORM.top, PLATFORM.right + 1, 2.6))
  shape(context, "#c75f62", () => {
    context.moveTo(-1, PLATFORM.top + 2.6)
    context.lineTo(PLATFORM.right, PLATFORM.top + 2.6)
    context.lineTo(PLATFORM.right - 1, PLATFORM.top + 7)
    context.lineTo(-1, PLATFORM.top + 7)
  })
}

/** The truck, driven `offset` units off to the right while trucks change. */
function drawTruck(context: Context, offset: number) {
  at(context, offset, 0, () => {
    shape(context, "#ff9a55", () =>
      context.rect(TRUCK.left, TRUCK.top, WIDTH - TRUCK.left + 20, TRUCK.bottom - TRUCK.top),
    )
    oval(context, "#ffd7a8", EMBLEM.x, EMBLEM.y, 8, 9.5)
    at(
      context,
      EMBLEM.x,
      EMBLEM.y,
      () => {
        oval(context, "#6b3f1d", 0, 0, 3.6, 5) // a coffee bean
        line(
          context,
          [
            [0.4, -4.4],
            [-0.8, 0],
            [0.4, 4.4],
          ],
          0.5,
          "#ffd7a8",
        )
      },
      0.4,
    )
    shape(context, "#b9c4cc", () => {
      context.moveTo(TRUCK.left, TRUCK.bottom - 2)
      context.lineTo(TRUCK.left - 7, FLOOR + 1)
      context.lineTo(TRUCK.left - 5, FLOOR + 1.5)
      context.lineTo(TRUCK.left + 1, TRUCK.bottom)
    })
    oval(context, "#2b2d31", WHEEL.x, WHEEL.y, 4.6, 4.6)
    oval(context, "#9ba4ad", WHEEL.x, WHEEL.y, 1.8, 1.8)
  })
}

/** Delivered bags, in a column on the platform. */
function drawPile(context: Context, count: number) {
  for (let i = 0; i < Math.min(count, MOST_PILED); i++)
    at(context, 8.5 + (i % 2 ? 0.5 : -0.5), PLATFORM.top - 1 - i * PILE_HEIGHT, () => drawBag(context))
}

function drawFlight(context: Context, flight: Flight) {
  const { x, y } = placeOf(flight)
  const lying = lyingFor(flight)
  if (lying !== undefined) {
    context.globalAlpha = 1 - lying / LYING // fading away as it lies there
    if (flight.kind === "bag") at(context, x, FLOOR, () => drawSpilled(context))
    else if (flight.kind === "pot") at(context, x, FLOOR - 0.8, () => drawBroken(context))
    else at(context, x, FLOOR - 2.4, () => DRAW[flight.kind](context))
    context.globalAlpha = 1
    return
  }
  // Bags tumble over and over; everything else comes as it was thrown.
  at(context, x, y, () => DRAW[flight.kind](context), flight.kind === "bag" ? flight.flown * 4 : 0)
}

/** Lives, truck and score along the top, as in the original. */
function drawScores(context: Context, { lives, level, score }: CoffeeCatch) {
  for (const [x, words] of [
    [2.6, `LIVES: ${lives}`],
    [25.7, `TRUCK: ${level}`],
    [48, `SCORE: ${score}`],
  ] as const)
    text(context, words, x, 4, { font: SCORE_FONT, fill: "#ffffff", align: "left", outline: 0.5 })
}

/** Big words across the screen, such as TRY AGAIN or the next truck. */
function announce(context: Context, words: string) {
  text(context, words, WIDTH / 2, 18, { font: "bold 6px sans-serif", fill: "#ffffff", outline: 0.8 })
}

/** Returns a function that opens the machine. */
export const createCoffeeCatch = () =>
  createArcadeMachine({
    game: "coffeeCatch",
    help: "Move the mouse or a finger, or press the arrow keys, to walk. Catch the bags of coffee, five at most, and at the platform on the left click, tap or press the space bar to drop each one off. Dodge everything else!",
    width: WIDTH,
    height: HEIGHT,
    touchKeys: {}, // played with the mouse or a finger, as in the original
    begin: () => new CoffeeCatch(),
    describe: ({ lives, delivered, level }) => `Lives ${lives} · Bags ${delivered} of ${bagsFor(level)}`,
    praise: ({ hasWon }) => (hasWon ? "Every truck is empty. Well done!" : undefined),
    onTap: (game) => game.dropOff(),
    onPoint: (game, x) => game.aim(x),
    draw(context, game) {
      drawScene(context)
      drawPile(context, game.delivered)
      // An empty truck drives off, and a full one comes in.
      const { changing } = game
      const half = CHANGE / 2
      drawTruck(context, DRIVE_OFF * (1 - Math.abs(changing - half) / half))
      for (const flight of game.flights) if (flight.isMissed) drawFlight(context, flight)
      if (game.dazed > 0 || game.lives === 0) {
        // Flattened under what hit it, in a crash: only its feet show.
        const { hitBy } = game
        for (const side of [-1, 1]) oval(context, ORANGE, game.x + side * 4, FLOOR - 0.3, 2.2, 0.9, 0.2)
        if (game.dazed > DAZED - CRASH_SHOWS) at(context, game.x, FLOOR - 7, () => drawCrash(context))
        if (hitBy === "bag")
          for (let i = 0; i < 3; i++) at(context, game.x + (i - 1) * 1.2, FLOOR - 1.6 - i * 1.8, () => drawBag(context))
        else if (hitBy) at(context, game.x, FLOOR - 3, () => DRAW[hitBy](context))
        announce(context, game.lives === 0 ? "GAME OVER" : "TRY AGAIN...")
        // Then a big, see-through count of 3, 2, 1 over the words, ending as it gets up.
        const count = Math.ceil(game.dazed)
        if (game.lives > 0 && count <= COUNT_FROM)
          text(context, `${count}`, WIDTH / 2, 19, { font: "bold 14px sans-serif", fill: "rgb(200 230 60 / 70%)" })
      } else {
        // Flippers up while carrying bags or with a bag in the air, and wobbling more under more bags.
        const isHolding = game.carried > 0 || game.flights.some(({ kind, isMissed }) => kind === "bag" && !isMissed)
        const wobble = game.carried >= 4 ? Math.sin(performance.now() / 90) * 0.02 * (game.carried - 3) : 0
        at(
          context,
          game.x,
          FLOOR,
          () => {
            drawPenguin(context, { color: BLUE, size: 14, isHolding })
            for (let i = 0; i < game.carried; i++)
              at(context, i % 2 ? 0.4 : -0.4, -HEAD - i * BAG_HEIGHT, () => drawBag(context))
          },
          wobble,
        )
      }
      for (const flight of game.flights) if (!flight.isMissed) drawFlight(context, flight)
      if (changing > 0) announce(context, changing > half ? "TRUCK UNLOADED!" : "NEXT TRUCK!")
      drawScores(context, game)
    },
  })

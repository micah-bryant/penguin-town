import {
  type Banner,
  type Crab,
  type Danger,
  FishingHole,
  HEIGHT,
  HOLE_X,
  HOOKED_FISH,
  SURFACE,
  type Swimmer,
  type Visitor,
  WIDTH,
} from "../sim/fishingHole"
import { createArcadeMachine } from "./arcade"
import { at, downward, drawFish, INK, larger, line, ORANGE, oval, shape, text } from "./cartoon"

type Context = CanvasRenderingContext2D

/** The top of the ice, where the crate, the tin and the penguin stand. */
const ICE = 18.3
/** The crate that caught fish go into, and how many fit before the rest are heaped beside it. */
const CRATE = { left: 26.3, right: 40.8, top: 9.2 }
const IN_CRATE = 7
/** Heads that stick out of the crate, at most, and how long their fish are. */
const HEADS = 5
const HEAD_LENGTH = 7
/**
 * The fish heaped beside the crate: how many to a layer, how much higher each layer is, and how many layers lie behind
 * the crate, with those above spilling over the front of it. The heap rises no higher than `top`, and piles wider
 * instead.
 */
const HEAP = { perLayer: 4, layerHeight: 1.5, layersBehind: 4, top: 2 }
/** The tip of the rod, above the hole, and where the tin of worms stands. */
const ROD_TIP = { x: HOLE_X, y: 4.6 }
const TIN = { x: 71, y: 16.4 }
/** What each banner says, in the game's own words. */
const WARNINGS: Record<Danger, [string, string]> = {
  jellyfish: ["Watch out!", "Jellyfish zap the line!"],
  shark: ["Sharks bite!", "Keep the worm clear of them!"],
  crab: ["Crabs under the ice", "snip the line by the hole!"],
}
/** How long a banner is, without the fish towing it. */
const BANNER = 49
/** The pink of worms. */
const WORM = "#f2a3b6"
/** The big fish's salmon red. */
const SALMON = "#e07a5f"
/** The card at the end: where it is, and the blue of its border. */
const CARD = { x: 22.5, y: 2.5, width: 55, height: 58, border: "#1a64c8" }

/** A number from 0 to 1 that is always the same for the same `i`, to scatter the heap of fish. */
const scatter = (i: number) => {
  const x = Math.sin(i * 12.9898) * 43758.5453
  return x - Math.floor(x)
}

/** A barrel 12 high, with its middle at the origin. */
function drawBarrel(context: Context) {
  shape(context, "#a86b3c", () => {
    context.moveTo(-3.6, -6)
    context.quadraticCurveTo(-5.4, 0, -3.6, 6)
    context.lineTo(3.6, 6)
    context.quadraticCurveTo(5.4, 0, 3.6, -6)
    context.closePath()
  })
  for (const y of [-3.6, 3.6])
    line(
      context,
      [
        [-4.4, y],
        [4.4, y],
      ],
      1.1,
      "#f2b632",
    )
  for (const x of [-1.6, 1.4])
    line(
      context,
      [
        [x, -5.6],
        [x * 1.2, 5.6],
      ],
      0.2,
      "#6d4322",
    )
}

/** A boot 9 long, with its middle at the origin. */
function drawBoot(context: Context) {
  shape(context, "#8b5a2b", () => {
    context.moveTo(-3.6, -4)
    context.lineTo(1, -4)
    context.lineTo(1.2, 0.4)
    context.quadraticCurveTo(4.6, 0.6, 4.6, 2.8)
    context.lineTo(-4, 2.8)
    context.closePath()
  })
  shape(context, "#3e2a18", () => context.rect(-4.2, 2.6, 9, 1.2))
  line(
    context,
    [
      [-0.4, -2.6],
      [0.8, -1.8],
      [-0.4, -1],
      [0.8, -0.2],
    ],
    0.2,
    "#e8d6b0",
  )
}

/** A blue and violet jellyfish about 11 wide, with pink stripes, trailing dark tentacles. */
function drawJellyfish(context: Context, age: number) {
  for (let i = -2; i <= 2; i++) {
    const sway = Math.sin(age * 4 + i) * 0.9
    line(
      context,
      [
        [i * 1.3, 1],
        [i * 1.3 + sway, 4],
        [i * 1.3 - sway, 7],
      ],
      0.3,
    )
  }
  shape(context, "#5d63d6", () => {
    context.moveTo(-5, 1.2)
    context.bezierCurveTo(-5.4, -6.6, 5.4, -6.6, 5, 1.2)
    context.quadraticCurveTo(0, -0.4, -5, 1.2)
  })
  for (const x of [-2.2, 0, 2.2])
    line(
      context,
      [
        [x * 0.8, -4],
        [x, 0.2],
      ],
      0.7,
      "#ef7fc8",
    )
}

/** A grey shark 26 long, facing left. */
function drawShark(context: Context) {
  shape(context, "#7e8c9c", () => {
    context.moveTo(-13, 0.6)
    context.bezierCurveTo(-11, -4.2, 6, -4.6, 10, -0.6)
    context.lineTo(13, -3.6)
    context.lineTo(12, 0.2)
    context.lineTo(13, 3.6)
    context.lineTo(10, 0.8)
    context.bezierCurveTo(5, 4, -10, 4, -13, 0.6)
  })
  shape(context, "#7e8c9c", () => {
    context.moveTo(-2, -3.4)
    context.lineTo(1, -7.4)
    context.lineTo(3, -3.3)
  })
  shape(
    context,
    "#e4eaf0",
    () => {
      context.moveTo(-12.6, 1)
      context.bezierCurveTo(-9, 3.4, 2, 3.6, 7, 1.4)
      context.bezierCurveTo(0, 1.8, -8, 1.6, -12.6, 1)
    },
    0,
  )
  line(
    context,
    [
      [-11.4, 1.4],
      [-8.4, 1.8],
    ],
    0.3,
  )
  oval(context, "#ffffff", -9, -1.2, 0.8, 0.8, 0.18)
  oval(context, INK, -9.2, -1.2, 0.35, 0.35, 0)
}

/** A tin of worms, the tin 4.6 high, with its middle at the origin. */
function drawTin(context: Context) {
  for (const [x, turn] of [
    [-0.8, -0.3],
    [0.7, 0.4],
  ] as const)
    at(
      context,
      x,
      -2.8,
      () =>
        line(
          context,
          [
            [0, 0],
            [0.3, -1.2],
            [-0.2, -2],
          ],
          0.7,
          WORM,
        ),
      turn,
    )
  shape(context, "#aeb6bf", () => context.rect(-1.7, -2.3, 3.4, 4.6))
  shape(context, "#cfd5db", () => context.ellipse(0, -2.3, 1.7, 0.5, 0, 0, 2 * Math.PI))
  line(
    context,
    [
      [-1.7, 0],
      [1.7, 0],
    ],
    0.2,
    "#7d8792",
  )
}

/** A little fish towing a cream banner that warns of the next danger. */
function drawBanner(context: Context, { width, warning }: Banner) {
  const half = width / 2
  const end = -half + BANNER
  at(context, half - 3, 0, () => drawFish(context, 6), 0, true)
  line(
    context,
    [
      [end, -4.2],
      [half - 6.5, 0],
      [end, 4.2],
    ],
    0.2,
  ) // the ropes
  shape(context, "#fff2c4", () => context.rect(-half, -4.25, BANNER, 8.5))
  const lettering = { font: "italic bold 3px sans-serif", maxWidth: BANNER - 3 }
  const [first, second] = WARNINGS[warning]
  text(context, first.toUpperCase(), -half + BANNER / 2, -1.7, lettering)
  text(context, second.toUpperCase(), -half + BANNER / 2, 2, lettering)
}

/** The red crab, upside down under the ice. */
function drawCrab(context: Context, { x, y, waited }: Readonly<Crab>) {
  at(context, x, y, () =>
    larger(context, 1.5, () => {
      for (const side of [-1, 1]) {
        for (const leg of [1, 2, 3])
          line(
            context,
            [
              [side * 1.6, 0],
              [side * (2.2 + leg), -1.2 - leg * 0.3],
            ],
            0.35,
          )
        at(context, side * 3.4, 1.6, () => oval(context, "#e0553f", 0, 0, 1.4, 1, 0.22), waited > 0 ? side * 0.8 : 0)
      }
      oval(context, "#e0553f", 0, 0, 3.2, 2)
      for (const side of [-1, 1]) oval(context, "#ffffff", side * 1, 1.4, 0.55, 0.55, 0.16)
    }),
  )
}

/** The big fish, its mouth open, `length` long and facing left. */
function drawBigFish(context: Context, length: number) {
  drawFish(context, length, SALMON)
  larger(context, length / 13, () =>
    shape(context, "#7a2a1e", () => {
      context.moveTo(-6.7, -0.4)
      context.lineTo(-4.9, 0.5)
      context.lineTo(-6.5, 1.2)
      context.closePath()
    }),
  )
}

/** Each swimmer, drawn to its size in the rules. Banners are drawn apart, in front of everything. */
const DRAW: Record<Exclude<Swimmer, "banner">, (context: Context, visitor: Visitor) => void> = {
  fish: (context, { width }) => drawFish(context, width),
  bigFish: (context, { width }) => drawBigFish(context, width),
  jellyfish: (context, { width, age }) => larger(context, width / 11, () => drawJellyfish(context, age)),
  barrel: (context, { height, age }) =>
    at(context, 0, 0, () => larger(context, height / 12, () => drawBarrel(context)), Math.sin(age * 1.5) * 0.25),
  boot: (context, { width }) => larger(context, width / 9, () => drawBoot(context)),
  shark: (context, { width }) => larger(context, width / 26, () => drawShark(context)),
  worms: (context, { height, age }) =>
    at(context, 0, 0, () => larger(context, height / 4.6, () => drawTin(context)), Math.sin(age * 2) * 0.3),
}

/** The snow on top, the edge of the ice with the hole in it, and the water below. */
function drawScene(context: Context) {
  context.fillStyle = "#fbfdff"
  context.fillRect(0, 0, WIDTH, SURFACE)
  context.fillStyle = downward(context, SURFACE, HEIGHT, ["#b5d7e3", "#7fb0dc", "#4d86cd"])
  context.fillRect(0, SURFACE, WIDTH, HEIGHT - SURFACE)
  shape(context, "#d9f1f8", () => {
    context.moveTo(-1, SURFACE - 1.6)
    context.quadraticCurveTo(30, SURFACE - 2.2, 60, SURFACE - 1.6)
    context.quadraticCurveTo(80, SURFACE - 1.2, WIDTH + 1, SURFACE - 1.8)
    context.lineTo(WIDTH + 1, SURFACE)
    context.lineTo(-1, SURFACE)
  })
  oval(context, "#a9d3e3", HOLE_X, ICE - 0.3, 5.3, 0.9)
}

/** The crate, with the first fish caught poking out of it, and the rest heaped on the ice beside it. */
function drawCatch(context: Context, caught: number) {
  const { left, right, top } = CRATE
  const middle = (left + right) / 2
  for (let i = 0; i < Math.min(caught, HEADS); i++) {
    const x = left + 2.5 + i * 2.2
    at(context, x, top + 0.5, () => drawFish(context, HEAD_LENGTH), Math.PI / 2 + (scatter(i) - 0.5) * 0.8)
  }
  // The rest are heaped on the ice beside it, clear of the worm count: narrower and further right higher up.
  const heaped = Math.max(0, caught - IN_CRATE)
  const bottom = ICE - 1.2
  const highest = Math.floor((bottom - HEAP.top) / HEAP.layerHeight)
  const heap = (from: number, to: number) => {
    for (let k = from; k < to; k++) {
      const layer = Math.floor(k / HEAP.perLayer)
      const rise = Math.min(layer, highest)
      const spread = Math.max(10, 15 - 0.6 * layer) + 3 * (layer - rise)
      const x = Math.min(22, 17 + 0.5 * layer) + (scatter(k + 100) - 0.5) * spread
      const y = bottom - rise * HEAP.layerHeight
      at(context, x, y, () => drawFish(context, 13), (scatter(k + 200) - 0.5) * 0.8, scatter(k + 300) < 0.5)
    }
  }
  const behind = Math.min(heaped, HEAP.layersBehind * HEAP.perLayer)
  heap(0, behind)
  shape(context, "#f9e49a", () => context.rect(left, top, right - left, ICE - top))
  shape(context, "#e9cd73", () => context.rect(left + 0.6, top - 0.6, right - left - 1.2, 1.2))
  text(context, `${caught}`, middle + 2.4, top + 3.2, { font: "italic bold 3.4px sans-serif", fill: "#3b2a12" })
  text(context, "FISH", middle + 2.4, top + 6.2, { font: "italic bold 2.2px sans-serif", fill: "#3b2a12" })
  line(
    context,
    [
      [left + 1.6, top + 4],
      [left + 3.6, top + 4],
      [left + 3.6, top + 5],
    ],
    0.3,
    "#3b2a12",
  )
  heap(behind, heaped)
}

/** The angler: a penguin side on, facing left, in its fishing hat and life vest, with its feet at the origin. */
function drawAngler(context: Context) {
  oval(context, ORANGE, -2.4, -0.1, 2.4, 0.7, 0.2) // the feet
  oval(context, INK, 0, -6.6, 3.6, 6.8)
  oval(context, "#ffffff", -1.5, -5.6, 2.1, 4.9, 0)
  shape(context, "#ff9a2e", () => {
    context.moveTo(-3.5, -8.6)
    context.quadraticCurveTo(0, -9.6, 3.2, -8.2)
    context.lineTo(3.4, -3)
    context.quadraticCurveTo(0, -1.6, -3.5, -2.8)
    context.closePath()
  })
  shape(context, ORANGE, () => {
    context.moveTo(-3, -10.3)
    context.lineTo(-5.6, -9.4)
    context.lineTo(-3, -8.6)
    context.closePath()
  })
  oval(context, "#ffffff", -1.7, -11, 0.9, 1.1, 0.18)
  oval(context, INK, -2.1, -10.9, 0.4, 0.55, 0)
  shape(context, INK, () => {
    context.moveTo(-0.4, -7.2)
    context.quadraticCurveTo(-3, -6.4, -4.6, -4)
    context.quadraticCurveTo(-2.4, -4.6, 0.6, -5.4)
    context.closePath()
  })
  shape(context, "#cdbb8a", () => {
    context.moveTo(-4.6, -12.8)
    context.quadraticCurveTo(0, -14, 4.4, -12.6)
    context.lineTo(2.6, -13.4)
    context.quadraticCurveTo(0.2, -17.2, -2.6, -13.5)
    context.closePath()
  })
}

/** The angler sits beside the hole, holding the rod out over it. */
function drawFisher(context: Context, isAsking: boolean) {
  line(
    context,
    [
      [59.8, 14.6],
      [ROD_TIP.x, ROD_TIP.y],
    ],
    0.5,
    "#3a2a1a",
  )
  at(context, 64.5, ICE, () => drawAngler(context))
  oval(context, "#8a8f96", 60.4, 15, 1.1, 1.1, 0.2) // the reel
  if (!isAsking) return
  // Without a worm, the penguin says how to put on another.
  shape(context, "#ffffff", () => context.roundRect(70, 1, 28, 6, 2))
  text(context, "Lift the hook and click for a worm", 84, 4, { font: "bold 2.2px sans-serif", maxWidth: 26 })
}

/** The worms left, top left, as in the original. */
function drawWorms(context: Context, worms: number) {
  line(
    context,
    [
      [3, 2],
      [4, 4.2],
      [3, 6.4],
      [4, 8.6],
    ],
    1,
    WORM,
  )
  text(context, `× ${worms}`, 5.6, 5.6, { font: "italic bold 6.5px sans-serif", align: "left" })
}

/** At the end, a card with a heading, the angler holding up a fish, and how many were caught. */
function drawCard(context: Context, { caught, hasWon }: FishingHole) {
  const { x, y, width, height, border } = CARD
  shape(context, "#ffffff", () => context.rect(x, y, width, height), 0)
  line(
    context,
    [
      [x, y],
      [x + width, y],
      [x + width, y + height],
      [x, y + height],
      [x, y],
    ],
    0.8,
    border,
  )
  const middle = x + width / 2
  const maxWidth = width - 6
  text(context, hasWon ? "YOU LANDED THE BIG FISH!" : "GAME OVER", middle, 8, { font: "bold 5px sans-serif", maxWidth })
  at(context, middle + 4.5, 45, () =>
    larger(context, 1.8, () => {
      drawAngler(context)
      at(context, -6.4, -8, () => drawFish(context, 9, hasWon ? SALMON : undefined), Math.PI / 2)
    }),
  )
  text(context, `You caught ${caught} fish!`, middle, 53, { font: "bold 4.5px sans-serif", maxWidth })
}

/** Returns a function that opens the machine. */
export const createFishingHole = () =>
  createArcadeMachine({
    game: "fishingHole",
    help: "Move the mouse or a finger, or press the arrow keys, to raise and lower the hook. When a fish bites, lift it out of the water and click, tap or press the space bar to land it. Barrels and boots knock fish off; jellyfish, sharks and the crab under the ice take the worm: then lift the hook and click for a new one. After 60 fish, catch the big one with a fish!",
    width: WIDTH,
    height: HEIGHT,
    touchKeys: {}, // played with the mouse or a finger, as in the original
    begin: () => new FishingHole(),
    describe: ({ worms, caught, hasFish, isBaited }) =>
      `Worms ${worms} · Fish ${caught}${hasFish ? " · A fish bites!" : isBaited ? "" : " · Put on a new worm"}`,
    praise: ({ hasWon }) => (hasWon ? "You caught the big fish!" : undefined),
    onTap: (game, _, y) => {
      game.aim(y) // a finger lifts the hook and lands the fish in one tap
      game.click()
    },
    onPoint: (game, _, y) => game.aim(y),
    draw(context, game) {
      const { hook, hasFish, isBaited, crab } = game
      drawScene(context)
      drawCatch(context, game.caught)
      at(context, TIN.x, TIN.y, () => drawTin(context))
      drawFisher(context, !isBaited && !game.isOver)
      drawWorms(context, game.worms)
      line(
        context,
        [
          [ROD_TIP.x, ROD_TIP.y],
          [hook.x, hook.y - 1],
        ],
        0.15,
        "#4b4f55",
      )
      if (crab) drawCrab(context, crab)
      for (const visitor of game.visitors) {
        const { kind } = visitor
        if (kind !== "banner")
          at(context, visitor.x, visitor.y, () => DRAW[kind](context, visitor), 0, visitor.speed > 0)
      }
      // A fish on the hook hangs head up.
      const { below, height } = HOOKED_FISH
      if (hasFish) at(context, hook.x, hook.y + below, () => drawFish(context, height), Math.PI / 2)
      line(
        context,
        [
          [hook.x, hook.y - 1],
          [hook.x, hook.y + 0.8],
          [hook.x - 1, hook.y + 0.8],
          [hook.x - 1, hook.y],
        ],
        0.3,
        "#5d636b",
      )
      if (isBaited && !hasFish)
        line(
          context,
          [
            [hook.x - 2, hook.y + 2],
            [hook.x - 0.6, hook.y + 0.6],
            [hook.x + 0.8, hook.y + 1.6],
            [hook.x + 2, hook.y + 3],
          ],
          0.8,
          WORM,
        )
      // Banners pass in front of everything, the worm too.
      for (const visitor of game.visitors)
        if (visitor.kind === "banner") at(context, visitor.x, visitor.y, () => drawBanner(context, visitor))
      if (game.isOver) drawCard(context, game)
    },
  })

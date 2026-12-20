import { CRAB_DEPTH, FishingHole, HEIGHT, SURFACE, type Swimmer, WIDTH } from "../sim/fishingHole"
import { createArcadeMachine } from "./arcade"
import { drawBox, drawDisc, drawSprite, type Sprite } from "./pixels"

const PENGUIN: Sprite = [
  "..kkkk...",
  ".kkkkkk..",
  ".kwkkwk..",
  ".kkoook..",
  "kkwwwwkk.",
  "kwwwwwwk.",
  "kwwwwwwk.",
  ".oo..oo..",
]
const LOOKS: Record<Swimmer, { sprite: Sprite; colors: Record<string, string> }> = {
  fish: { sprite: ["..yy...y", ".yyyyyyy", "ykyyyyy.", ".yyyyyyy", "..yy...y"], colors: { y: "#ffd23f", k: "#222" } },
  jellyfish: {
    sprite: [".pppp.", "pppppp", "pkppkp", "pppppp", "p.p.p.", ".p.p.p", "p.p.p."],
    colors: { p: "#f58fd0", k: "#7a2a63" },
  },
  barrel: {
    sprite: [".bbbb.", "bbbbbb", "dddddd", "bbbbbb", "dddddd", "bbbbbb", ".bbbb."],
    colors: { b: "#a8693a", d: "#5d3a1f" },
  },
  boot: {
    sprite: ["..bb..", "..bb..", "..bb..", "..bbb.", "bbbbbb", "dddddd"],
    colors: { b: "#7a5a3a", d: "#3a2a1a" },
  },
  shark: {
    sprite: [
      "......gg..........",
      ".....ggg.........g",
      "..ggggggggggggg.gg",
      ".gkgggggggggggggg.",
      "gwwwgggggggggg.gg.",
      ".wwwwwwwwgggg....g",
      "..wwwwwww.........",
    ],
    colors: { g: "#7e8c9c", w: "#dfe6ee", k: "#111" },
  },
  worms: {
    sprite: [".ppp.", "sssss", "sllls", "sllls", "sssss"],
    colors: { p: "#f08a8a", s: "#9aa3ad", l: "#d8433a" },
  },
  bigFish: {
    sprite: [
      "....ggggg.........",
      "..ggggggggggg....g",
      ".gkggggggggggg..gg",
      "ggggggggggggggggg.",
      ".gggggggggggggg.gg",
      "..ggggggggggg....g",
      "....ggggg.........",
    ],
    colors: { g: "#8d97a5", k: "#111" },
  },
}

/** Pictures face left: those that swim right are turned around. */
function drawSwimmer(
  context: CanvasRenderingContext2D,
  kind: Swimmer,
  box: { x: number; y: number; width: number; height: number },
  toRight: boolean,
) {
  const { sprite, colors } = LOOKS[kind]
  context.save()
  if (toRight) {
    context.translate(2 * box.x, 0)
    context.scale(-1, 1)
  }
  drawSprite(context, sprite, colors, box)
  context.restore()
}

/** Returns a function that opens the machine. */
export const createFishingHole = () =>
  createArcadeMachine({
    game: "fishingHole",
    help: "Arrow keys, or pointing at the water, move the hook. Pull fish up through the hole, and dodge everything else. A crab lives at the bottom!",
    width: WIDTH,
    height: HEIGHT,
    touchKeys: { up: "Up", down: "Down" },
    begin: () => new FishingHole(),
    describe: ({ worms, caught }) => `Worms ${worms} · Fish ${caught}`,
    praise: ({ hasWon }) => (hasWon ? "You caught the big fish!" : undefined),
    onPoint: (game, _, y) => game.aim(y),
    draw(context, game) {
      const { hook, visitors, hasFish, isBaited } = game
      drawBox(context, "#bfe4f7", { x: WIDTH / 2, y: SURFACE / 4, width: WIDTH, height: SURFACE / 2 })
      drawBox(context, "#eef8fd", { x: WIDTH / 2, y: (SURFACE * 3) / 4, width: WIDTH, height: SURFACE / 2 })
      drawBox(context, "#1f5d93", { x: WIDTH / 2, y: (SURFACE + HEIGHT) / 2, width: WIDTH, height: HEIGHT - SURFACE })
      drawBox(context, "#16466f", {
        x: WIDTH / 2,
        y: (CRAB_DEPTH + HEIGHT) / 2 + 2,
        width: WIDTH,
        height: HEIGHT - CRAB_DEPTH - 4,
      })
      drawBox(context, "#1f5d93", { x: WIDTH / 2, y: SURFACE - 1.5, width: 10, height: 3 }) // the hole
      drawSprite(
        context,
        PENGUIN,
        { k: "#2b5fc7", w: "#ffffff", o: "#ff9a2e" },
        { x: WIDTH / 2 - 10, y: SURFACE - 8, width: 9, height: 9 },
      )
      // The rod and the line.
      context.strokeStyle = "#5d3a1f"
      context.lineWidth = 0.8
      context.beginPath()
      context.moveTo(WIDTH / 2 - 7, SURFACE - 8)
      context.lineTo(WIDTH / 2, SURFACE - 14)
      context.stroke()
      context.strokeStyle = "#ffffff"
      context.lineWidth = 0.3
      context.beginPath()
      context.moveTo(WIDTH / 2, SURFACE - 14)
      context.lineTo(hook.x, hook.y)
      context.stroke()
      // A crab, which is out of the way unless the hook goes too low.
      drawSprite(
        context,
        ["r.....r", "rr...rr", ".rrrrr.", "rkrrrkr", ".r.r.r."],
        { r: "#e0553f", k: "#111" },
        { x: WIDTH / 2 + 3, y: HEIGHT - 4, width: 9, height: 6 },
      )
      for (const { kind, speed, ...box } of visitors) drawSwimmer(context, kind, box, speed > 0)
      if (hasFish) drawSwimmer(context, "fish", { x: hook.x, y: hook.y + 3, width: 4, height: 8 }, false)
      drawBox(context, "#c9d1d9", { x: hook.x, y: hook.y, width: 0.8, height: hook.height })
      if (isBaited && !hasFish) drawDisc(context, "#f08a8a", hook.x, hook.y + 1.5, 1.2)
    },
  })

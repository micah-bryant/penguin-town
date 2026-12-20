import { FishingHole, HEIGHT, SURFACE, type Swimmer, WIDTH } from "../sim/fishingHole"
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
    colors: { g: "#d8433a", k: "#111" },
  },
}

/** It walks upside down, under the ice. */
const CRAB: Sprite = [".r.r.r.", "rkrrrkr", ".rrrrr.", "rr...rr", "r.....r"]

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
    help: "Move the mouse, a finger or the arrow keys up and down to move the hook. Pull fish up through the hole. Barrels and boots knock fish off; jellyfish, sharks and the crab under the ice take your worm. After 60 fish, catch the big one with a fish!",
    width: WIDTH,
    height: HEIGHT,
    touchKeys: {}, // played with the mouse or a finger, as in the original
    begin: () => new FishingHole(),
    describe: ({ worms, caught, hasFish }) => `Worms ${worms} · Fish ${caught}${hasFish ? " · A fish bites!" : ""}`,
    praise: ({ hasWon }) => (hasWon ? "You caught the big fish!" : undefined),
    onPoint: (game, _, y) => game.aim(y),
    draw(context, game) {
      const { hook, visitors, hasFish, isBaited, crab } = game
      drawBox(context, "#bfe4f7", { x: WIDTH / 2, y: SURFACE / 4, width: WIDTH, height: SURFACE / 2 })
      drawBox(context, "#eef8fd", { x: WIDTH / 2, y: (SURFACE * 3) / 4, width: WIDTH, height: SURFACE / 2 })
      drawBox(context, "#1f5d93", { x: WIDTH / 2, y: (SURFACE + HEIGHT) / 2, width: WIDTH, height: HEIGHT - SURFACE })
      drawBox(context, "#16466f", { x: WIDTH / 2, y: HEIGHT - 2, width: WIDTH, height: 4 }) // the lake's floor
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
      if (crab) drawSprite(context, CRAB, { r: "#e0553f", k: "#111" }, crab)
      for (const { kind, speed, ...box } of visitors) drawSwimmer(context, kind, box, speed > 0)
      if (hasFish) drawSwimmer(context, "fish", { x: hook.x, y: hook.y + 3, width: 4, height: 8 }, false)
      drawBox(context, "#c9d1d9", { x: hook.x, y: hook.y, width: 0.8, height: hook.height })
      if (isBaited && !hasFish) drawDisc(context, "#f08a8a", hook.x, hook.y + 1.5, 1.2)
    },
  })

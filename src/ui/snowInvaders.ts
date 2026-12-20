import { HEIGHT, SnowInvaders, WIDTH } from "../sim/snowInvaders"
import { createArcadeMachine } from "./arcade"
import { drawBox, drawDisc, drawSprite, type Sprite } from "./pixels"

const YETI: Sprite = [
  "..w...w..",
  "..wwwww..",
  ".wwwwwww.",
  ".wkwwwkw.",
  "wwwwwwwww",
  "w.wbbbw.w",
  "..w...w..",
  ".ww...ww.",
]
const FLAKE: Sprite = [
  "....w....",
  ".w..w..w.",
  "..wwwww..",
  "..wkwkw..",
  "wwwwwwwww",
  "..wwwww..",
  ".w..w..w.",
  "....w....",
]
const PENGUIN: Sprite = [
  "...kkk...",
  "..kkkkk..",
  "..kwkwk..",
  "..kkokk..",
  ".kkwwwkk.",
  ".kwwwwwk.",
  "..wwwww..",
  "..oo.oo..",
]
const PENGUIN_COLORS = { k: "#3f6fd8", w: "#ffffff", o: "#ff9a2e" }
const RANK_COLORS = ["#ff8fc7", "#b49bff", "#7fe3ff", "#a5f0b5"]

/** Returns a function that opens the machine. */
export const createSnowInvaders = () =>
  createArcadeMachine({
    game: "snowInvaders",
    help: "Arrow keys move and the space bar throws snowballs. Don't let the invaders land!",
    width: WIDTH,
    height: HEIGHT,
    touchKeys: { left: "Left", right: "Right", fire: "Throw" },
    begin: () => new SnowInvaders(),
    describe: ({ lives }) => `Lives ${lives}`,
    draw(context, { invaders, snowballs, icicles, player, isSafe }) {
      drawBox(context, "#101a3a", { x: WIDTH / 2, y: HEIGHT / 2, width: WIDTH, height: HEIGHT })
      drawBox(context, "#e9f4fb", { x: WIDTH / 2, y: HEIGHT - 1.5, width: WIDTH, height: 3 })
      for (const invader of invaders) {
        const hop = Math.floor(invader.x / 2) % 2 // they hop as they go
        drawSprite(
          context,
          invader.rank % 2 === 0 ? FLAKE : YETI,
          { w: RANK_COLORS[invader.rank]!, k: "#101a3a", b: "#ffffff" },
          { ...invader, y: invader.y - hop * 0.8 },
        )
      }
      for (const { x, y, width } of snowballs) drawDisc(context, "#ffffff", x, y, width / 2)
      for (const icicle of icicles) drawBox(context, "#8fe1ff", icicle)
      context.globalAlpha = isSafe ? 0.5 : 1
      drawSprite(context, PENGUIN, PENGUIN_COLORS, player)
    },
  })

import { HEIGHT, StarRun, WIDTH } from "../sim/starRun"
import { createArcadeMachine } from "./arcade"
import { drawBox, drawDisc, drawSprite, type Sprite } from "./pixels"

const SHIP: Sprite = ["....r....", "...www...", "...wbw...", "..wwwww..", ".wwwwwww.", "rwwwwwwwr", "r..y.y..r"]
const SHIP_COLORS = { w: "#dfe8f5", b: "#4fb7ee", r: "#e0403a", y: "#ffb727" }

/** Returns a function that opens the machine. */
export const createStarRun = () =>
  createArcadeMachine({
    game: "starRun",
    help: "Arrow keys move and the space bar fires. Hit every red target with the few shots you have. An orange button opens orange gates.",
    width: WIDTH,
    height: HEIGHT,
    touchKeys: { left: "Left", right: "Right", fire: "Fire" },
    begin: () => new StarRun(),
    describe: ({ lives, shotsLeft }) => `Lives ${lives} · Shots ${shotsLeft}`,
    praise: ({ hasWon, score }) => (hasWon ? `You cleared every level with ${score} points!` : undefined),
    draw(context, { targets, walls, switch: lever, shots, ship }) {
      drawBox(context, "#0c1030", { x: WIDTH / 2, y: HEIGHT / 2, width: WIDTH, height: HEIGHT })
      for (let i = 0; i < 40; i++)
        drawDisc(context, "#8f9ad0", (i * 37) % WIDTH, (i * 53) % HEIGHT, 0.3 + (i % 3) * 0.12)
      for (const wall of walls) drawBox(context, wall.isGate ? "#ff9a2e" : "#7b86a8", wall)
      if (lever) {
        drawDisc(context, "#ffffff", lever.x, lever.y, lever.width / 2)
        drawDisc(context, "#ff9a2e", lever.x, lever.y, lever.width / 2 - 1)
      }
      for (const target of targets) {
        drawBox(context, target.isHit ? "#b58a1e" : "#8c1f2a", target)
        drawBox(context, target.isHit ? "#ffd65c" : "#ff5a5a", {
          ...target,
          width: target.width - 2,
          height: target.height - 2,
        })
      }
      for (const shot of shots) drawBox(context, "#a5f0b5", shot)
      drawSprite(context, SHIP, SHIP_COLORS, ship)
    },
  })

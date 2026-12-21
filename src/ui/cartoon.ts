// Drawing in the style of the original minigames: flat colors inside dark, rounded outlines.

type Context = CanvasRenderingContext2D

/** The near-black of outlines, eyes and most words. */
export const INK = "#1d1d1f"
/** The orange of penguins' beaks and feet. */
export const ORANGE = "#ffa51f"
/** Outlines are this wide, in the game's units. */
const OUTLINE = 0.28
/** How much larger than usual things are being drawn, so that outlines stay as wide. */
let enlarged = 1

/** Fills a path drawn by `trace`, and outlines it. */
export function shape(context: Context, fill: string, trace: () => void, outline = OUTLINE) {
  context.beginPath()
  trace()
  context.fillStyle = fill
  context.fill()
  if (outline <= 0) return
  context.lineWidth = outline / enlarged
  context.lineJoin = context.lineCap = "round"
  context.strokeStyle = INK
  context.stroke()
}

export function oval(context: Context, fill: string, x: number, y: number, rx: number, ry: number, outline = OUTLINE) {
  shape(context, fill, () => context.ellipse(x, y, rx, ry, 0, 0, 2 * Math.PI), outline)
}

/** A line in ink, or another color. */
export function line(context: Context, points: readonly [number, number][], width = OUTLINE, color = INK) {
  context.beginPath()
  for (const [x, y] of points) context.lineTo(x, y)
  context.lineWidth = width / enlarged
  context.lineJoin = context.lineCap = "round"
  context.strokeStyle = color
  context.stroke()
}

/** Draws with the origin moved to a place, turned and flipped, and puts everything back afterwards. */
export function at(context: Context, x: number, y: number, draw: () => void, turn = 0, isFlipped = false) {
  context.save()
  context.translate(x, y)
  context.rotate(turn)
  if (isFlipped) context.scale(-1, 1)
  draw()
  context.restore()
}

/** Draws `times` larger than usual, with outlines as wide as ever. */
export function larger(context: Context, times: number, draw: () => void) {
  const before = enlarged
  enlarged *= times
  context.save()
  context.scale(times, times)
  try {
    draw()
  } finally {
    context.restore()
    enlarged = before
  }
}

interface Lettering {
  /** A CSS font, sized in the game's units. */
  font: string
  fill?: string
  align?: CanvasTextAlign
  /** How wide an ink outline goes round the letters, if any. */
  outline?: number
  /** The words are squeezed to fit this width, if they are wider. */
  maxWidth?: number
}

/** Words with their middle at the height `y`, and their start, middle or end at `x`. */
export function text(
  context: Context,
  words: string,
  x: number,
  y: number,
  { font, fill = INK, align = "center", outline = 0, maxWidth }: Lettering,
) {
  context.font = font
  context.textAlign = align
  context.textBaseline = "middle"
  if (outline > 0) {
    context.lineWidth = outline / enlarged
    context.lineJoin = "round"
    context.strokeStyle = INK
    context.strokeText(words, x, y, maxWidth)
  }
  context.fillStyle = fill
  context.fillText(words, x, y, maxWidth)
}

/** A star with a point straight up and its middle at the origin, stretched `wide` times as wide as it is high. */
export function star(context: Context, fill: string, points: number, outer: number, inner: number, wide = 1) {
  shape(context, fill, () => {
    for (let i = 0; i < 2 * points; i++) {
      const angle = (i * Math.PI) / points - Math.PI / 2
      const radius = i % 2 ? inner : outer
      context.lineTo(Math.cos(angle) * radius * wide, Math.sin(angle) * radius)
    }
    context.closePath()
  })
}

/** A top-to-bottom gradient from the height `from` to `to`. */
export function downward(context: Context, from: number, to: number, colors: readonly string[]) {
  const gradient = context.createLinearGradient(0, from, 0, to)
  for (const [i, color] of colors.entries()) gradient.addColorStop(i / (colors.length - 1), color)
  return gradient
}

interface PenguinLook {
  /** The body's color: the player's penguin is blue. */
  color: string
  /** Height from feet to the top of the head, in units. */
  size: number
  /** Flippers up over the head, holding something. */
  isHolding?: boolean
}

/** A penguin standing with its feet at the origin, facing the viewer. */
export function drawPenguin(context: Context, { color, size, isHolding }: PenguinLook) {
  larger(context, size / 16, () => {
    // Flippers, behind the body.
    for (const side of [-1, 1]) {
      shape(context, color, () => {
        if (isHolding) {
          context.moveTo(side * 3.5, -10)
          context.quadraticCurveTo(side * 7.5, -13, side * 5.5, -17)
          context.quadraticCurveTo(side * 4.5, -13.5, side * 2.5, -12)
        } else {
          context.moveTo(side * 3.6, -10)
          context.quadraticCurveTo(side * 7, -6, side * 6.2, -3.5)
          context.quadraticCurveTo(side * 4.5, -6, side * 3.2, -6)
        }
      })
    }
    shape(context, color, () => {
      context.moveTo(0, -16)
      context.bezierCurveTo(3.4, -16, 4.6, -12, 4.6, -8)
      context.bezierCurveTo(5.4, -3, 4.6, -0.6, 0, -0.6)
      context.bezierCurveTo(-4.6, -0.6, -5.4, -3, -4.6, -8)
      context.bezierCurveTo(-4.6, -12, -3.4, -16, 0, -16)
    })
    shape(
      context,
      "#ffffff",
      () => {
        context.moveTo(0, -11.5)
        context.bezierCurveTo(3.4, -11.5, 4, -4, 3.2, -2)
        context.bezierCurveTo(2.2, -0.8, -2.2, -0.8, -3.2, -2)
        context.bezierCurveTo(-4, -4, -3.4, -11.5, 0, -11.5)
      },
      0,
    )
    // Face: eyes and beak.
    for (const side of [-1, 1]) {
      oval(context, "#ffffff", side * 1.1, -13, 1, 1.3, 0.2)
      oval(context, INK, side * 0.85, -12.8, 0.45, 0.6, 0)
    }
    shape(
      context,
      ORANGE,
      () => {
        context.moveTo(-1.8, -11.4)
        context.quadraticCurveTo(0, -12.4, 1.8, -11.4)
        context.quadraticCurveTo(0, -9.4, -1.8, -11.4)
      },
      0.2,
    )
    for (const side of [-1, 1])
      shape(
        context,
        ORANGE,
        () => {
          context.moveTo(side * 0.6, -0.9)
          context.quadraticCurveTo(side * 5, -1.6, side * 4.6, 0)
          context.quadraticCurveTo(side * 2.5, 0.5, side * 0.6, 0)
        },
        0.2,
      )
  })
}

/** A yellow fish facing left, `length` long, with its middle at the origin. */
export function drawFish(context: Context, length = 18, color = "#f8c537") {
  larger(context, length / 13, () => {
    shape(context, color, () => {
      context.moveTo(4.6, 0)
      context.lineTo(6.6, -2.2)
      context.quadraticCurveTo(6, 0, 6.6, 2.2)
      context.closePath()
    })
    shape(context, color, () => {
      context.moveTo(-6.4, 0.2)
      context.bezierCurveTo(-5, -2.6, 2, -2.8, 4.8, 0)
      context.bezierCurveTo(2, 2.6, -4.6, 2.6, -6.4, 0.2)
    })
    shape(context, color, () => {
      context.moveTo(-1, -1.9)
      context.lineTo(1.2, -3)
      context.lineTo(2.2, -1.7)
    })
    line(
      context,
      [
        [-0.4, -0.6],
        [0.6, 0.2],
        [-0.4, 1],
      ],
      0.2,
    )
    oval(context, "#ffffff", -4.2, -0.6, 0.9, 0.9, 0.18)
    oval(context, INK, -4.4, -0.6, 0.35, 0.35, 0)
  })
}

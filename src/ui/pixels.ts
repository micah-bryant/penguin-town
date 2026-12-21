import type { Box } from "../sim/arcade"

/** A picture made of letters: each stands for a color, and a dot for nothing. */
export type Sprite = readonly string[]

/** Draws a picture so that it fills a box. */
export function drawSprite(
  context: CanvasRenderingContext2D,
  sprite: Sprite,
  colors: Record<string, string>,
  { x, y, width, height }: Box,
) {
  const [wide, high] = [width / sprite[0]!.length, height / sprite.length]
  for (const [row, letters] of sprite.entries())
    for (let column = 0; column < letters.length; column++) {
      const color = colors[letters[column]!]
      if (!color) continue
      context.fillStyle = color
      // A little larger, so that no lines show between the pixels.
      context.fillRect(x - width / 2 + column * wide, y - height / 2 + row * high, wide * 1.08, high * 1.08)
    }
}

/** Fills a box with one color. */
export function drawBox(context: CanvasRenderingContext2D, color: string, { x, y, width, height }: Box) {
  context.fillStyle = color
  context.fillRect(x - width / 2, y - height / 2, width, height)
}

/** Fills a circle with one color. */
export function drawDisc(context: CanvasRenderingContext2D, color: string, x: number, y: number, radius: number) {
  context.fillStyle = color
  context.beginPath()
  context.arc(x, y, radius, 0, 2 * Math.PI)
  context.fill()
}

import { expect, test } from "vitest"
import { flakeTexture } from "../../src/render/snowfall"

test("a snowflake is white all over, and fades from its middle to nothing at its edge", () => {
  const { data, width } = flakeTexture().image as { data: Uint8Array; width: number }
  const dot = (x: number, y: number) => Array.from(data.slice((y * width + x) * 4, (y * width + x) * 4 + 4))
  const middle = width / 2
  expect(dot(middle, middle)).toEqual([255, 255, 255, 255])
  expect(dot(0, 0)).toEqual([255, 255, 255, 0])
  const outward = [2, 6, 10, 14].map((away) => dot(middle + away, middle)[3]!)
  expect(outward).toEqual(outward.toSorted((a, b) => b - a))
  expect(new Set(outward).size).toBe(4)
})

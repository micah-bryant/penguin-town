import { expect, test } from "vitest"
import { coastRadius } from "../../src/render/island"
import { GRID_SIZE } from "../../src/sim/grid"

test("every tile lies on the snow, inside the coast", () => {
  const half = GRID_SIZE / 2
  for (let i = -half; i <= half; i++) {
    for (const [x, z] of [[i, half], [i, -half], [half, i], [-half, i]] as const) {
      expect(coastRadius(Math.atan2(z, x))).toBeGreaterThan(Math.hypot(x, z) + 0.2)
    }
  }
})

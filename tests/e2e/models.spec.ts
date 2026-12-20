import { catalogEntry, OBJECT_TYPES } from "../../src/sim/catalog"
import { GRID_SIZE } from "../../src/sim/grid"
import { writeSave } from "../../src/sim/save"
import { Island } from "../../src/sim/state"
import { expect, test } from "./fixtures"

/** Every landmark, spread out, and then something on each tile that is left. */
function fullIsland(): string {
  const island = new Island()
  island.load({ coins: 1e9, objects: [] })
  const spots = Array.from({ length: GRID_SIZE ** 2 }, (_, i) => ({ x: i % GRID_SIZE, z: Math.floor(i / GRID_SIZE), rotation: 0 }) as const)
  for (const type of OBJECT_TYPES.filter((each) => catalogEntry(each).unique)) spots.some((spot) => island.place(type, spot))
  const rest = OBJECT_TYPES.filter((type) => !catalogEntry(type).unique)
  for (const [i, spot] of spots.entries()) rest.some((_, k) => island.place(rest[(i + k) % rest.length]!, spot))
  return writeSave(island)
}

test("a full island with one of everything stays cheap to draw", async ({ page }) => {
  await page.addInitScript((save) => (localStorage["penguin-tycoon:island"] = save), fullIsland())
  await page.goto("?stats")
  const stats = page.locator(".stats")
  await expect(stats).toContainText("draw calls")
  for (const type of OBJECT_TYPES.filter((each) => catalogEntry(each).unique)) {
    await expect(page.getByRole("button", { name: catalogEntry(type).name })).toContainText("built")
  }
  await page.screenshot({ path: "test-results/models-full.png" })
  const [, calls, triangles] = (await stats.innerText()).match(/\| (\d+) draw calls \| (\d+) triangles/)!.map(Number)
  console.log(`full island: ${calls} draw calls, ${triangles} triangles`)
  expect(calls).toBeLessThan(110)
  expect(triangles).toBeLessThan(600_000)
})

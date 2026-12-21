import type { Page } from "@playwright/test"
import { catalogEntry, OBJECT_TYPES } from "../../src/sim/catalog"
import { GRID_SIZE } from "../../src/sim/grid"
import type { SavedObject } from "../../src/sim/save"
import { Island } from "../../src/sim/state"
import { expect, test } from "./fixtures"
import { storeIsland } from "./parts"

/** Every landmark, spread out, and then something on each tile that is left. */
function fullIsland(): SavedObject[] {
  const island = new Island()
  const spots = Array.from(
    { length: GRID_SIZE ** 2 },
    (_, i) => ({ x: i % GRID_SIZE, z: Math.floor(i / GRID_SIZE), rotation: 0 }) as const,
  )
  for (const type of OBJECT_TYPES.filter((each) => catalogEntry(each).unique))
    spots.some((spot) => island.place(type, spot))
  const rest = OBJECT_TYPES.filter((type) => !catalogEntry(type).unique)
  for (const [i, spot] of spots.entries()) rest.some((_, k) => island.place(rest[(i + k) % rest.length]!, spot))
  return [...island.objects]
}

/**
 * Makes chance the same in every run, and the crowd a costly one. One penguin in fifty is Santa and one in fifty walks
 * a pet, when a draw comes out below 0.02, and each costs something to draw. An island this full only has room for some
 * 36 penguins, so mostly there are one or none of either. Here every 13th draw comes out that low, and no other, which
 * gives three Santas (only about one such island in two hundred has more) and three pets.
 *
 * The draws are a fixed sequence, not one fixed number, because Three.js makes its ids from them. It starts again when
 * the game reads the island, since how many draws came before can depend on what finished downloading first.
 */
const fixChance = (page: Page) =>
  page.addInitScript(() => {
    if (window !== window.top) return
    let draws = 0
    let state = 1
    Math.random = () => {
      // Mulberry32, a small generator of numbers from a seed.
      state = (state + 0x6d2b79f5) | 0
      let bits = Math.imul(state ^ (state >>> 15), state | 1)
      bits ^= bits + Math.imul(bits ^ (bits >>> 7), bits | 61)
      const luck = ((bits ^ (bits >>> 14)) >>> 0) / 2 ** 32
      return ++draws % 13 === 0 ? luck * 0.02 : 0.02 + luck * 0.98
    }
    const { getItem } = Storage.prototype
    Storage.prototype.getItem = function (key) {
      if (key === "penguin-town:island") {
        draws = 0
        state = 2
      }
      return getItem.call(this, key)
    }
  })

// Christmas costs a little more: glowing lights where four landmarks and the pine trees had none, Santa's suit while
// a Santa is about, and decorations on everything.
const BUDGETS = [
  { christmas: "off", calls: 130, triangles: 750_000 },
  { christmas: "on", calls: 145, triangles: 950_000 },
]

for (const { christmas, calls: mostCalls, triangles: mostTriangles } of BUDGETS)
  test(`a full island with one of everything stays cheap to draw, with Christmas ${christmas}`, async ({ page }) => {
    test.slow() // a full island takes a while without a graphics card
    await fixChance(page)
    await storeIsland(page, fullIsland())
    await page.goto(`?stats&christmas=${christmas}`)
    const stats = page.locator(".stats")
    await expect(stats).toContainText(/\| [1-9]\d* draw calls/) // 0 until the first picture is drawn
    const landmarks = OBJECT_TYPES.filter((type) => catalogEntry(type).unique)
    const built = page.getByRole("navigation", { name: "Build" }).getByRole("button").filter({ hasText: "built" })
    await expect(built).toHaveCount(landmarks.length)
    await page.screenshot({ path: `test-results/models-full-christmas-${christmas}.png` })
    const [, calls, triangles] = (await stats.innerText()).match(/\| (\d+) draw calls \| (\d+) triangles/)!.map(Number)
    console.log(`full island: ${calls} draw calls, ${triangles} triangles`)
    expect(calls).toBeLessThan(mostCalls)
    expect(triangles).toBeLessThan(mostTriangles)
  })

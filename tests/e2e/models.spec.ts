import type { Page } from "@playwright/test"
import { expect, test } from "./fixtures"

/**
 * Makes chance the same in every run, and the crowd a costly one. One penguin in fifty is Santa and one in fifty walks
 * a pet, when a draw comes out below 0.02, and each costs something to draw. Here every 15th draw comes out that low,
 * and no other, which makes 11 of the 175 penguins Santa. Only about one island in 4,200 has more.
 *
 * The draws are a fixed sequence, not one fixed number, because Three.js makes its ids from them. It starts again when
 * the game makes the speed readout, just before the penguins, since how many draws came before can depend on what
 * finished downloading first.
 */
const fixChance = (page: Page) =>
  page.addInitScript(() => {
    let draws = 0
    let state = 1
    Math.random = () => {
      // Mulberry32, a small generator of numbers from a seed.
      state = (state + 0x6d2b79f5) | 0
      let bits = Math.imul(state ^ (state >>> 15), state | 1)
      bits ^= bits + Math.imul(bits ^ (bits >>> 7), bits | 61)
      const luck = ((bits ^ (bits >>> 14)) >>> 0) / 2 ** 32
      return ++draws % 15 === 0 ? luck * 0.02 : 0.02 + luck * 0.98
    }
    const { createElement } = Document.prototype
    Document.prototype.createElement = function (this: Document, name: string, options?: ElementCreationOptions) {
      if (name === "output") {
        draws = 0
        state = 2
      }
      return createElement.call(this, name, options)
    }
  })

// Christmas costs a little more: glowing lights where some buildings and the pine trees had none, Santa's suit while
// a Santa is about, and decorations on everything.
// The calls grow by nine once penguins near by are drawn whole and those far away simply; at Christmas, Santa always is whole.
// Close above what is drawn now, to catch growth that nobody meant. Pets are the costliest for their size, at 1,200 each.
const BUDGETS = [
  { christmas: "off", calls: 42, triangles: 420_000 },
  { christmas: "on", calls: 54, triangles: 580_000 },
]

for (const { christmas, calls: mostCalls, triangles: mostTriangles } of BUDGETS)
  test(`the island and its penguins stay cheap to draw, with Christmas ${christmas}`, async ({ page }) => {
    await fixChance(page)
    await page.goto(`?stats&christmas=${christmas}`)
    const stats = page.locator(".stats")
    await expect(stats).toContainText(/\| [1-9]\d* draw calls/) // 0 until the first picture is drawn
    await page.screenshot({ path: `test-results/models-christmas-${christmas}.png` })
    const [, calls, triangles] = (await stats.innerText()).match(/\| (\d+) draw calls \| (\d+) triangles/)!.map(Number)
    console.log(`Christmas ${christmas}: ${calls} draw calls, ${triangles} triangles`)
    expect(calls).toBeLessThan(mostCalls)
    expect(triangles).toBeLessThan(mostTriangles)
    expect(triangles, "nothing is missing").toBeGreaterThan(mostTriangles * 0.9)
  })

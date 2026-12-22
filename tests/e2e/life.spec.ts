import type { Page } from "@playwright/test"
import { expect, test } from "./fixtures"
import { stopTime } from "./parts"
import { goToFrontOf, onScreen, onThing, standing } from "./tiles"

/** Open sea in the south-east corner, where only falling snow can change the picture. */
const seaPicture = (page: Page) => page.screenshot({ clip: { x: 1060, y: 590, width: 210, height: 120 } })

test("snow falls over the island", async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "no-preference" })
  await page.goto("")
  await page.screenshot({ path: "test-results/life.png" })
  const before = await seaPicture(page)
  await expect.poll(async () => (await seaPicture(page)).equals(before)).toBe(false)
})

test("nothing moves by itself when the player prefers less motion", async ({ page }) => {
  await page.clock.install({ time: "2026-12-20T12:00:00" })
  await page.goto("")
  await page.clock.pauseAt("2026-12-20T13:00:00") // so that the Snow Forts' clock stays at one minute
  await page.clock.fastForward(1000) // enough to draw the first picture
  const before = await page.screenshot()
  await page.clock.fastForward(10_000)
  expect((await page.screenshot()).equals(before)).toBe(true)
})

test("penguins have a snowball fight at the Snow Forts", async ({ page }) => {
  await stopTime(page)
  const forts = standing("snowForts")
  /**
   * Pictures of the two spots where penguins stand in each fort, as `snowForts` in src/sim/plans/snow.ts has them. In the
   * blue one, only their heads show above the wall.
   */
  const inForts = async (name: string) => {
    const camera = await goToFrontOf(page, forts, 0, -0.5)
    await page.screenshot({ path: `test-results/snowball-fight-${name}.png` })
    const between = (right: number, back: number, up: number) => {
      const [x, y] = onScreen(page, ...onThing(forts, right, back), up, camera)
      return page.screenshot({ clip: { x: x - 90, y: y - 25, width: 180, height: 50 } })
    }
    return { red: await between(-0.48, -2.1, 0.4), blue: await between(0.43, 1.03, 0.4) }
  }

  // With less motion nothing moves, so each picture shows how the penguins started out. At 0.9 a new penguin never
  // starts out at a place that it can walk to, and its tile is near the end of the free tiles, which run row by row: in
  // the south, past the forts.
  await page.addInitScript(() => (Math.random = () => 0.9))
  await page.goto("")
  const empty = await inForts("empty")
  // Below 0.5 each starts out at a place, as long as there are spots left. These numbers are spread evenly, and there
  // are many more penguins than spots, so the forts are never missed.
  await page.addInitScript(() => {
    let draws = 0
    Math.random = () => (++draws * 0.618034) % 0.5
  })
  await page.reload()
  const taken = await inForts("taken")
  expect(taken.red.equals(empty.red)).toBe(false)
  expect(taken.blue.equals(empty.blue)).toBe(false)
})

import type { Page } from "@playwright/test"
import { expect, test } from "./fixtures"
import { catalogEntry, OBJECT_TYPES } from "../../src/sim/catalog"
import { selected, storeIsland } from "./parts"
import { onScreen } from "./tiles"

/** Open snow, away from the panels. */
const snowPicture = (page: Page) => page.screenshot({ clip: { x: 380, y: 420, width: 520, height: 120 } })

test("snow falls over the island", async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "no-preference" })
  await page.goto("") // an empty island, without penguins, so only snow can change the picture
  await page.screenshot({ path: "test-results/life.png" })
  const before = await snowPicture(page)
  await expect.poll(async () => (await snowPicture(page)).equals(before)).toBe(false)
})

test("nothing moves by itself when the player prefers less motion", async ({ page }) => {
  await page.clock.install()
  await storeIsland(page, [{ type: "coffeeShop", x: 22, z: 22, rotation: 0 }]) // brings penguins
  await page.goto("")
  await page.clock.fastForward(100) // enough to draw the first picture
  const before = await page.screenshot()
  await page.clock.fastForward(10_000)
  expect((await page.screenshot()).equals(before)).toBe(true)
})

test("penguins have a snowball fight at the Snow Forts", async ({ page }) => {
  const forts = { type: "snowForts", x: 22, z: 23, rotation: 0 } as const
  await storeIsland(page, [forts])
  // Where the forts are on the screen, from the ground to above the clock tower. With less motion nothing moves.
  const corners = [21.5, 24.5].flatMap((x) =>
    [22.5, 26.5].flatMap((z) => [0, 1.8].map((up) => onScreen(page, x, z, up))),
  )
  const [left, top] = [0, 1].map((k) => Math.min(...corners.map((corner) => corner[k]!)))
  const [right, bottom] = [0, 1].map((k) => Math.max(...corners.map((corner) => corner[k]!)))
  const fortsPicture = () =>
    page.screenshot({ clip: { x: left!, y: top!, width: right! - left!, height: bottom! - top! } })
  const startWith = (luck: number) => page.addInitScript((value) => (Math.random = () => value), luck)

  await startWith(0.9) // the three penguins it brings start out strolling, and far from it
  await page.goto("")
  const empty = await fortsPicture()
  await startWith(0.3) // they start out at the forts, mid-throw
  await page.reload()
  expect((await fortsPicture()).equals(empty)).toBe(false)
  await page.mouse.move(640, 360)
  for (let i = 0; i < 12; i++) await page.mouse.wheel(0, -400) // closer, for the picture
  await page.screenshot({ path: "test-results/snowball-fight.png" })
})

test("the classic layout places everything there can be one of", async ({ page }) => {
  await page.goto("")
  await page.getByRole("button", { name: "Island menu" }).click()
  await page.getByRole("button", { name: "Classic layout: place everything" }).click()
  await page.getByRole("button", { name: "Replace my island" }).click()
  await expect(page.getByRole("dialog")).toBeHidden()
  const built = page.getByRole("navigation", { name: "Build" }).getByRole("button").filter({ hasText: "built" })
  await expect(built).toHaveCount(OBJECT_TYPES.filter((type) => catalogEntry(type).unique).length)
  await page.screenshot({ path: "test-results/classic-layout.png" })
  await page.mouse.click(...onScreen(page, 18, 24, 0.4))
  await expect(selected(page)).toContainText("Night Club")
})

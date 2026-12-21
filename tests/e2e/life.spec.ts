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
  await storeIsland(page, [{ type: "snowForts", x: 22, z: 23, rotation: 0 }])
  // Where a penguin stands in each fort, as `snowForts` in src/sim/outdoors.ts has them: the forts' middle is at
  // 23, 24.5, and the plan's y runs toward the back. Seen from about the height of its head.
  const inRedFort = onScreen(page, 23 - 0.7, 24.5 + 1.05, 0.4)
  const inBlueFort = onScreen(page, 23 - 0.04, 24.5 - 0.68, 0.4)
  const around = ([x, y]: [number, number], path?: string) =>
    page.screenshot({ clip: { x: x - 14, y: y - 14, width: 28, height: 28 }, path })
  // With less motion nothing moves, so each picture shows how the penguins started out.
  const startWith = (luck: number) => page.addInitScript((value) => (Math.random = () => value), luck)

  // At 0.9 a new penguin never starts out at a place, and its tile is near the end of the free tiles, which run row
  // by row: in a high z row, past the forts.
  await startWith(0.9)
  await page.goto("")
  const [redEmpty, blueEmpty] = [await around(inRedFort), await around(inBlueFort)]
  // At 0.3 each of the three starts out at a fort: in the second free visit of the five, the second of the four left
  // and the first of the three left. That is two in the red fort and one in the blue, part way through a throw.
  await startWith(0.3)
  await page.reload()
  expect((await around(inRedFort, "test-results/snowball-fight-red.png")).equals(redEmpty)).toBe(false)
  expect((await around(inBlueFort, "test-results/snowball-fight-blue.png")).equals(blueEmpty)).toBe(false)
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

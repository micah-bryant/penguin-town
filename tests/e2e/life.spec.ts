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
  await storeIsland(page, [{ type: "coffeeShop", x: 15, z: 15, rotation: 0 }]) // brings penguins
  await page.goto("")
  await page.clock.fastForward(100) // enough to draw the first picture
  const before = await snowPicture(page)
  await page.clock.fastForward(10_000)
  expect((await snowPicture(page)).equals(before)).toBe(true)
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
  await page.mouse.click(...onScreen(page, 12, 16, 0.4))
  await expect(selected(page)).toContainText("Night Club")
})

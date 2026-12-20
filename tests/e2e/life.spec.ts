import type { Page } from "@playwright/test"
import { expect, test } from "./fixtures"
import { menuItem, selected, storeIsland } from "./parts"
import { onScreen } from "./tiles"

const shop = { type: "coffeeShop", x: 15, z: 15, rotation: 0 }
const village = JSON.stringify({ version: 2, objects: [shop, { ...shop, type: "theater", x: 8 }] })

/** Open snow beside the shops, away from the panels. */
const snowPicture = (page: Page) => page.screenshot({ clip: { x: 380, y: 420, width: 520, height: 120 } })

test("snow falls over the island", async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "no-preference" })
  await storeIsland(page, village)
  await page.goto("")
  await page.screenshot({ path: "test-results/life.png" })
  const before = await snowPicture(page)
  await expect.poll(async () => (await snowPicture(page)).equals(before)).toBe(false)
})

test("nothing moves by itself when the player prefers less motion", async ({ page }) => {
  await page.clock.install()
  await storeIsland(page, village)
  await page.goto("")
  await page.clock.fastForward(100) // enough to draw the first picture
  const before = await snowPicture(page)
  await page.clock.fastForward(10_000)
  expect((await snowPicture(page)).equals(before)).toBe(true)
})

test("the classic layout places every building", async ({ page }) => {
  await storeIsland(page, JSON.stringify({ version: 2, objects: [] }))
  await page.goto("")
  await page.getByRole("button", { name: "Island menu" }).click()
  await page.getByRole("button", { name: "Classic layout: place every building" }).click()
  await page.getByRole("button", { name: "Replace my island" }).click()
  await expect(page.getByRole("dialog")).toBeHidden()
  await expect(menuItem(page, "Lighthouse")).toBeDisabled() // there can only be one
  await page.screenshot({ path: "test-results/classic-layout.png" })
  await page.mouse.click(...onScreen(page, 12, 16, 0.4))
  await expect(selected(page)).toContainText("Night Club")
})

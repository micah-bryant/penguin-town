import type { Page } from "@playwright/test"
import { expect, test } from "./fixtures"
import { hud, menuItem, selected, storeIsland } from "./parts"
import { onScreen } from "./tiles"

const shop = { type: "coffeeShop", x: 15, z: 15, rotation: 0, level: 1 }
const village = JSON.stringify({ version: 2, coins: 0, objects: [shop, { ...shop, type: "theater", x: 8 }] })

/** Open snow beside the shops, away from the panels and the coin labels. */
const snowPicture = (page: Page) => page.screenshot({ clip: { x: 380, y: 420, width: 520, height: 120 } })

test("the island moves, and shops show what they earn", async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "no-preference" })
  await storeIsland(page, village)
  await page.goto("")
  await expect(page.locator(".coin-pops span").first()).toHaveText(/^\+\d+$/, { timeout: 30_000 })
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
  await expect(page.locator(".coin-pops")).toHaveCount(0)
})

test("free build gives enough coins to build anything", async ({ page }) => {
  await page.goto("")
  await expect(menuItem(page, "Theater")).toBeDisabled()
  await hud(page).getByRole("button", { name: "Island menu" }).click()
  await page.getByRole("button", { name: "Free build: get 1,000,000 coins" }).click()
  await expect(page.getByRole("dialog")).toBeHidden()
  await expect(hud(page)).toContainText("1,000,500 coins")
  await expect(menuItem(page, "Theater")).toBeEnabled()
})

test("the classic layout places every building and leaves the coins alone", async ({ page }) => {
  await storeIsland(page, JSON.stringify({ version: 2, coins: 40_000, objects: [] }))
  await page.goto("")
  await hud(page).getByRole("button", { name: "Island menu" }).click()
  await page.getByRole("button", { name: "Classic layout: place every building" }).click()
  await page.getByRole("button", { name: "Replace my island" }).click()
  await expect(page.getByRole("dialog")).toBeHidden()
  await expect(hud(page)).toContainText(/\b4\d,\d{3} coins/)
  await expect(menuItem(page, "Lighthouse")).toBeDisabled() // there can only be one
  await page.screenshot({ path: "test-results/classic-layout.png" })
  await page.mouse.click(...onScreen(page, 12, 16, 0.4))
  await expect(selected(page)).toContainText("Night Club")
})

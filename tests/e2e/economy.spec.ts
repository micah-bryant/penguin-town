import type { Page } from "@playwright/test"
import { expect, test } from "./fixtures"
import { onScreen } from "./tiles"

const hud = (page: Page) => page.getByRole("region", { name: "Island" })
const menuItem = (page: Page, name: string) => page.getByRole("navigation", { name: "Build" }).getByRole("button", { name })
const selected = (page: Page) => page.getByRole("region", { name: "Selected" })
const coins = async (page: Page) => Number((await hud(page).locator("strong").innerText()).replace(/\D/g, ""))

test.beforeEach(async ({ page }) => {
  await page.goto("")
})

test("a shop costs coins, earns them back, and can be upgraded", async ({ page }) => {
  await expect(hud(page)).toContainText("500 coins")
  await expect(menuItem(page, "Theater")).toBeDisabled()
  await menuItem(page, "Coffee Shop").click()
  await page.mouse.click(...onScreen(page, 16, 16))
  await page.keyboard.press("Escape")
  await expect(hud(page)).toContainText("+29/min")
  const before = await coins(page)
  expect(before).toBeLessThan(360)
  await expect.poll(() => coins(page), { timeout: 20_000 }).toBeGreaterThan(before)

  await page.mouse.click(...onScreen(page, 16, 16))
  await expect(selected(page)).toContainText("Coffee Shop, level 1")
  await selected(page).getByRole("button", { name: "Upgrade: 225" }).click()
  await expect(selected(page)).toContainText("Coffee Shop, level 2")
  await expect(selected(page).getByRole("button", { name: "Upgrade: 450" })).toBeDisabled()
  await page.screenshot({ path: "test-results/economy-selected.png" })
  await selected(page).getByRole("button", { name: "Sell: +375" }).click()
  expect(await coins(page)).toBeGreaterThanOrEqual(500)
  await expect(hud(page)).toContainText("+0/min")
})

test("explains what drives happiness", async ({ page }) => {
  await menuItem(page, "Igloo").click()
  await page.mouse.click(...onScreen(page, 16, 16))
  await page.keyboard.press("Escape")
  await expect(hud(page)).toContainText("Happiness 58%") // 14 good against 10 bad
  await hud(page).getByText("Happiness 58%").click()
  await expect(hud(page)).toContainText("Fun: 4")
  await expect(hud(page)).toContainText("Crowding: 0")
  await expect(hud(page)).toContainText("Income: 108% of normal")
  await page.screenshot({ path: "test-results/economy-happiness.png" })
})

test("stops placing when the coins run out", async ({ page }) => {
  await menuItem(page, "Pizza Parlor").click()
  await page.mouse.click(...onScreen(page, 10, 10))
  await page.mouse.click(...onScreen(page, 20, 10))
  await expect(page.getByRole("region", { name: "Placing" })).toContainText("not enough coins")
  await menuItem(page, "Pizza Parlor").click() // pressing it again puts it away
  await expect(page.getByRole("region", { name: "Placing" })).toBeHidden()
  await page.mouse.click(...onScreen(page, 20, 10))
  await expect(selected(page)).toBeHidden()
})

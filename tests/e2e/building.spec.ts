import type { Page } from "@playwright/test"
import { expect, test } from "./fixtures"
import { onScreen } from "./tiles"

const menuItem = (page: Page, name: string) => page.getByRole("navigation", { name: "Build" }).getByRole("button", { name })
const selected = (page: Page) => page.getByRole("region", { name: "Selected" })
const clickTile = (page: Page, x: number, z: number) => page.mouse.click(...onScreen(page, x, z))

async function expectTile(page: Page, x: number, z: number, name: string | undefined) {
  await clickTile(page, x, z)
  if (name) await expect(selected(page)).toContainText(name)
  else await expect(selected(page)).toBeHidden()
}

test.beforeEach(async ({ page }) => {
  await page.goto("")
})

test("builds, selects, moves and sells", async ({ page }) => {
  await menuItem(page, "Coffee Shop").click()
  await expect(menuItem(page, "Coffee Shop")).toHaveAttribute("aria-pressed", "true")
  await clickTile(page, 10, 10)
  await page.mouse.move(...onScreen(page, 11, 10))
  await page.screenshot({ path: "test-results/building-blocked.png" })
  await clickTile(page, 11, 10) // overlaps, so nothing happens
  await page.mouse.move(...onScreen(page, 16, 12))
  await page.screenshot({ path: "test-results/building-allowed.png" })
  await page.keyboard.press("Escape")
  await expect(menuItem(page, "Coffee Shop")).toHaveAttribute("aria-pressed", "false")

  await expectTile(page, 10, 10, "Coffee Shop")
  await selected(page).getByRole("button", { name: "Move" }).click()
  await clickTile(page, 20, 14)
  await expect(selected(page)).toContainText("Coffee Shop")
  await page.screenshot({ path: "test-results/building-moved.png" })
  await expectTile(page, 10, 10, undefined)
  await expectTile(page, 20, 14, "Coffee Shop")

  await selected(page).getByRole("button", { name: "Sell" }).click()
  await expect(selected(page)).toBeHidden()
  await expectTile(page, 20, 14, undefined)
})

test("R turns a building before it is placed", async ({ page }) => {
  await menuItem(page, "Pizza Parlor").click() // 3 wide, 2 deep
  await page.mouse.move(...onScreen(page, 12, 12))
  await page.keyboard.press("r")
  await clickTile(page, 12, 12)
  await page.keyboard.press("Escape")
  await expectTile(page, 12, 11, "Pizza Parlor")
  await expectTile(page, 12, 13, "Pizza Parlor")
  await expectTile(page, 14, 12, undefined)
})

test("dragging paints an unbroken path and leaves the camera alone", async ({ page }) => {
  await menuItem(page, "Path").click()
  await page.mouse.move(...onScreen(page, 8, 8))
  await page.mouse.down()
  await page.mouse.move(...onScreen(page, 20, 14)) // one big jump
  await page.mouse.up()
  await page.keyboard.press("Escape")
  await page.screenshot({ path: "test-results/building-path.png" })
  for (const [x, z] of [[8, 8], [14, 11], [20, 14]] as const) await expectTile(page, x, z, "Path")
})

test("dragging with a building in hand moves the camera instead of building", async ({ page }) => {
  await menuItem(page, "Igloo").click()
  await page.mouse.move(640, 300)
  await page.mouse.down()
  await page.mouse.move(640, 340, { steps: 4 })
  await page.mouse.move(640, 300, { steps: 4 })
  await page.mouse.move(700, 330, { steps: 4 })
  await page.mouse.up()
  await page.keyboard.press("Escape")
  await page.mouse.click(700, 330)
  await expect(selected(page)).toBeHidden()
})

test("Escape cancels a move and puts the building back", async ({ page }) => {
  await menuItem(page, "Igloo").click()
  await clickTile(page, 10, 10)
  await page.keyboard.press("Escape")
  await expectTile(page, 10, 10, "Igloo")
  await selected(page).getByRole("button", { name: "Move" }).click()
  await page.mouse.move(...onScreen(page, 20, 10))
  await page.keyboard.press("Escape")
  await expectTile(page, 20, 10, undefined)
  await expectTile(page, 10, 10, "Igloo")
})

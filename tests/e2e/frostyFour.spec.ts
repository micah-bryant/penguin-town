import type { Page } from "@playwright/test"
import { expect, test } from "./fixtures"
import { selected, storeIsland } from "./parts"
import { onScreen } from "./tiles"

const board = (page: Page) => page.getByRole("dialog", { name: "Frosty Four" })
const column = (page: Page, number: number) => board(page).getByRole("button", { name: `Column ${number},` })

async function openBoard(page: Page) {
  const objects = [{ type: "skiLodge", x: 14, z: 14, rotation: 0, level: 1 }]
  await storeIsland(page, JSON.stringify({ version: 2, coins: 0, objects }))
  await page.goto("")
  await page.mouse.click(...onScreen(page, 15, 15, 0.4))
  await selected(page).getByRole("button", { name: "Go inside" }).click()
  await page.getByRole("button", { name: "Play Frosty Four" }).click()
}

test("two players share the board in the Ski Lodge until one wins, and then play again", async ({ page }) => {
  await openBoard(page)
  const status = board(page).getByRole("status")
  await expect(status).toContainText("Star's turn")
  for (const number of [1, 1, 2, 2, 3, 3]) await column(page, number).click()
  await expect(column(page, 1)).toHaveAccessibleName("Column 1, from the bottom: Star, Moon")
  await column(page, 7).click()
  await expect(status).toContainText("Moon's turn")
  await board(page).getByRole("button", { name: "Undo" }).click()
  await column(page, 4).click()
  await expect(status).toHaveText("Star wins!")
  await expect(column(page, 5)).toBeDisabled()
  await page.screenshot({ path: "test-results/frosty-four.png" })

  await board(page).getByRole("button", { name: "New game" }).click()
  await expect(status).toContainText("Moon's turn")
  await expect(column(page, 1)).toHaveAccessibleName("Column 1, from the bottom: empty")
})

test("closing the board leads back to the lodge and keeps the game", async ({ page }) => {
  await openBoard(page)
  await column(page, 4).click()
  await page.keyboard.press("Escape")
  await expect(board(page)).toBeHidden()
  await expect(page.getByRole("dialog", { name: "Ski Lodge" })).toBeVisible()
  await page.getByRole("button", { name: "Play Frosty Four" }).click()
  await expect(column(page, 4)).toHaveAccessibleName("Column 4, from the bottom: Star")
})

for (const [width, height] of [
  [360, 640],
  [740, 360],
] as const) {
  test(`the whole board fits and is easy to tap at ${width}x${height}`, async ({ page }) => {
    await openBoard(page)
    await page.setViewportSize({ width, height })
    await page.screenshot({ path: `test-results/frosty-four-${width}.png` })
    for (const button of await board(page).getByRole("button").all()) {
      const { x, y, width: wide, height: high } = (await button.boundingBox())!
      expect(Math.min(wide, high)).toBeGreaterThanOrEqual(44)
      expect(Math.min(x, y)).toBeGreaterThanOrEqual(0)
      expect(x + wide).toBeLessThanOrEqual(width)
      expect(y + high).toBeLessThanOrEqual(height)
    }
  })
}

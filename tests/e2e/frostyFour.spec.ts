import type { Page } from "@playwright/test"
import { expect, test } from "./fixtures"
import { expectInReach, room, selected, STAR_COLOR, storeIsland } from "./parts"
import { onScreen } from "./tiles"

const board = (page: Page) => room(page, "Frosty Four")
const column = (page: Page, number: number) => board(page).getByRole("button", { name: `Column ${number},` })

async function openBoard(page: Page) {
  await storeIsland(page, [{ type: "skiLodge", x: 21, z: 21, rotation: 0 }])
  await page.goto("")
  await page.mouse.click(...onScreen(page, 22, 22, 0.4))
  await selected(page).getByRole("button", { name: "Go inside" }).click()
  await page.getByRole("button", { name: "Play Frosty Four" }).click()
}

test("two players share the board in the Ski Lodge until one wins, and then play again", async ({ page }) => {
  await openBoard(page)
  const status = board(page).getByRole("status")
  await expect(status).toContainText("Star's turn")
  await expect(board(page).locator(".ice")).toHaveCSS("box-shadow", `${STAR_COLOR} 0px 0px 0px 5px`) // framed in Star's color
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
  await expect(room(page, "Ski Lodge")).toBeVisible()
  await page.getByRole("button", { name: "Play Frosty Four" }).click()
  await expect(column(page, 4)).toHaveAccessibleName("Column 4, from the bottom: Star")
})

test("playing on two phones shows how to invite the other one, and Cancel brings the game back", async ({ page }) => {
  await page.context().grantPermissions(["microphone"]) // for its own address, without the internet: see twoPhones
  await openBoard(page)
  await column(page, 4).click()
  await board(page).getByRole("button", { name: "Play on two phones" }).click()
  await expect(board(page).getByRole("img", { name: "QR code" })).toBeVisible()
  await expect(column(page, 4)).toBeHidden() // the steps take the board's place
  await board(page).getByRole("button", { name: "Cancel" }).click()
  await expect(column(page, 4)).toHaveAccessibleName("Column 4, from the bottom: Star")
  await expect(board(page).getByRole("img", { name: "QR code" })).toHaveCount(0)
})

test("a game played with the keyboard ends at New game, and Escape only closes the board", async ({ page }) => {
  await openBoard(page)
  for (const number of [1, 1, 2, 2, 3, 3]) await column(page, number).press("Enter")
  await column(page, 4).focus()
  for (let i = 0; i < 3; i++) await page.keyboard.down("Enter") // held a little too long
  await page.keyboard.up("Enter")
  await expect(board(page).getByRole("status")).toHaveText("Star wins!")
  await expect(board(page).getByRole("button", { name: "New game" })).toBeFocused()
  await page.keyboard.press("Escape")
  await expect(board(page)).toBeHidden()
  await expect(room(page, "Ski Lodge")).toBeVisible()
  await page.keyboard.press("Escape")
  await expect(room(page, "Ski Lodge")).toBeHidden()
  await expect(selected(page)).toContainText("Ski Lodge") // neither Escape reached the island
})

for (const [width, height] of [
  [360, 640],
  [740, 360],
] as const) {
  test(`the whole board fits and is easy to tap at ${width}x${height}`, async ({ page }) => {
    await openBoard(page)
    await page.setViewportSize({ width, height })
    await page.screenshot({ path: `test-results/frosty-four-${width}.png` })
    await expect(board(page).getByRole("button")).toHaveCount(11) // seven columns, and four below the rules
    await expectInReach(board(page), width, height)
  })

  test(`the steps to play on two phones fit at ${width}x${height}`, async ({ page }) => {
    await page.context().grantPermissions(["microphone"]) // for its own address, without the internet: see twoPhones
    await openBoard(page)
    await page.setViewportSize({ width, height })
    await board(page).getByRole("button", { name: "Play on two phones" }).click()
    await expect(board(page).getByRole("img", { name: "QR code" })).toBeVisible()
    await page.screenshot({ path: `test-results/frosty-four-pairing-${width}.png` })
    await expectInReach(board(page), width, height)
  })
}

import type { Page } from "@playwright/test"
import { expect, test } from "./fixtures"
import { arrivedIn, expectInReach, room, selected, STAR_COLOR, storeIsland } from "./parts"
import { onScreen } from "./tiles"

const board = (page: Page) => room(page, "Mancala")
const cup = (page: Page, player: "Star" | "Moon", number: number) =>
  board(page).getByRole("button", { name: `${player}'s cup ${number}:` })
const store = (page: Page, player: "Star" | "Moon") => board(page).getByRole("img", { name: `${player}'s store` })

async function openBoard(page: Page) {
  await storeIsland(page, [{ type: "coffeeShop", x: 22, z: 22, rotation: 0 }])
  await page.goto("")
  await page.mouse.click(...onScreen(page, 22.5, 22.5, 0.4))
  await selected(page).getByRole("button", { name: "Go inside" }).click()
  await page.getByRole("button", { name: "Go upstairs" }).click()
  await arrivedIn(page, "Book Room")
  await page.getByRole("button", { name: "Play Mancala" }).click()
}

test("two players take turns, go again and capture at the board in the Book Room", async ({ page }) => {
  await openBoard(page)
  const status = board(page).getByRole("status")
  await expect(status).toHaveText("Star's turn.")
  await expect(cup(page, "Moon", 1)).toBeDisabled()
  await expect(board(page).locator(".beans")).toHaveCSS("box-shadow", `${STAR_COLOR} 0px 0px 0px 5px`) // framed in Star's color
  await cup(page, "Star", 3).click()
  await expect(status).toHaveText("Star goes again.")
  await expect(store(page, "Star")).toHaveAccessibleName("Star's store: 1 bean")
  await expect(cup(page, "Star", 3)).toBeDisabled() // it is empty now
  await board(page).getByRole("button", { name: "Undo" }).click()
  await expect(status).toHaveText("Star's turn.")

  await cup(page, "Star", 6).click()
  await cup(page, "Moon", 6).click()
  await cup(page, "Star", 1).click()
  await expect(status).toHaveText("Star captured 5 beans. Moon's turn.")
  await expect(store(page, "Star")).toHaveAccessibleName("Star's store: 7 beans")
  await page.screenshot({ path: "test-results/mancala.png" })
})

test("a whole game ends with the score, and then the other player starts", async ({ page }) => {
  await openBoard(page)
  const enabled = board(page).locator(".cups button:enabled")
  const status = board(page).getByRole("status")
  // Always the first cup on the page that can be played, which makes a game of 23 turns.
  for (let move = 0; move < 23; move++) await enabled.first().press("Enter")
  await expect(status).toContainText("Moon wins, 38 to 10!")
  const again = board(page).getByRole("button", { name: "New game" })
  await expect(again).toBeFocused()
  await again.click()
  await expect(status).toHaveText("Moon's turn.")
})

test.describe("with movement", () => {
  test.use({ contextOptions: { reducedMotion: "no-preference" } })

  test("beans travel one by one, and a quick next turn doesn't lose any", async ({ page }) => {
    await openBoard(page)
    const numbers = board(page).locator(".beans b")
    const atOnce = await cup(page, "Star", 1).evaluate(
      (first: HTMLButtonElement, second) => {
        first.click()
        const left = first.textContent
        ;(second as HTMLButtonElement).click() // before the other beans have arrived
        return left
      },
      await cup(page, "Moon", 1).elementHandle(),
    )
    expect(atOnce).toBe("3") // the first of its four beans has left
    // Moon's store and cups from 6 to 1, then Star's store and cups from 1 to 6
    await expect(numbers).toHaveText(["0", "4", "5", "5", "5", "5", "0", "0", "0", "5", "5", "5", "5", "4"])
  })

  test("captured beans travel to the store as well", async ({ page }) => {
    await openBoard(page)
    await cup(page, "Star", 6).click()
    await cup(page, "Moon", 6).click()
    await cup(page, "Star", 1).click()
    const numbers = ["1", "0", "4", "4", "5", "5", "0", "7", "0", "6", "6", "5", "5", "0"]
    await expect(board(page).locator(".beans b")).toHaveText(numbers)
  })
})

for (const [width, height] of [
  [360, 640],
  [740, 360],
] as const) {
  test(`the whole Mancala board fits and is easy to tap at ${width}x${height}`, async ({ page }) => {
    await openBoard(page)
    await page.setViewportSize({ width, height })
    await page.screenshot({ path: `test-results/mancala-${width}.png` })
    await expect(board(page).getByRole("button")).toHaveCount(16) // twelve cups, and four below the rules
    await expectInReach(board(page), width, height)
  })
}

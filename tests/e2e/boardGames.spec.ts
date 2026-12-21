import type { Page } from "@playwright/test"
import { expect, test } from "./fixtures"
import { expectInReach, MOON_COLOR, room, selected, STAR_COLOR, storeIsland } from "./parts"
import { onScreen } from "./tiles"

// Chess and checkers, on the tables in the Coffee Shop.

type Name = "Chess" | "Checkers"

const squareOf = (page: Page, game: Name, name: string) =>
  room(page, game).getByRole("button", { name: new RegExp(`^${name}:`) })

async function openBoard(page: Page, game: Name) {
  await storeIsland(page, [{ type: "coffeeShop", x: 22, z: 22, rotation: 0 }])
  await page.goto("")
  await page.mouse.click(...onScreen(page, 22.5, 22.5, 0.4))
  await selected(page).getByRole("button", { name: "Go inside" }).click()
  await page.getByRole("button", { name: `Play ${game}` }).click()
}

/** Makes moves such as "e2e4": the first square, then the second. */
async function play(page: Page, game: Name, moves: string) {
  for (const move of moves.split(" ")) {
    await squareOf(page, game, move.slice(0, 2)).click()
    await squareOf(page, game, move.slice(2)).click()
  }
}

test("two players play chess until checkmate, take it back, and start again", async ({ page }) => {
  await openBoard(page, "Chess")
  const status = room(page, "Chess").getByRole("status")
  await expect(status).toHaveText("Star's turn.")
  await squareOf(page, "Chess", "b1").click()
  await expect(squareOf(page, "Chess", "c3")).toHaveAccessibleName("c3: empty, go here")
  await page.screenshot({ path: "test-results/chess.png" })
  await squareOf(page, "Chess", "b1").click() // puts it down again
  await expect(squareOf(page, "Chess", "c3")).toBeDisabled()

  await play(page, "Chess", "f2f3 e7e5 g2g4 d8h4")
  await expect(status).toHaveText("Checkmate! Moon wins!")
  await expect(squareOf(page, "Chess", "h4")).toHaveAccessibleName("h4: Moon's queen")
  await room(page, "Chess").getByRole("button", { name: "Undo" }).click()
  await expect(status).toHaveText("Moon's turn.")
  await room(page, "Chess").getByRole("button", { name: "New game" }).click()
  await expect(status).toHaveText("Moon's turn.")
  await expect(squareOf(page, "Chess", "f2")).toHaveAccessibleName("f2: Star's pawn")
  await play(page, "Chess", "e7e5 f2f3 d8h4")
  await expect(status).toHaveText("Star is in check.")
})

test("New game puts down a piece that was picked up", async ({ page }) => {
  await openBoard(page, "Chess")
  await play(page, "Chess", "e2e4")
  await squareOf(page, "Chess", "b8").click() // Moon's, and Moon also starts the next game
  await expect(squareOf(page, "Chess", "c6")).toBeEnabled()
  await room(page, "Chess").getByRole("button", { name: "New game" }).click()
  await expect(squareOf(page, "Chess", "c6")).toBeDisabled()
})

test.describe("with movement", () => {
  test.use({ contextOptions: { reducedMotion: "no-preference" } })

  test("a piece slides to its new square", async ({ page }) => {
    await openBoard(page, "Chess")
    await squareOf(page, "Chess", "e2").click()
    const sliding = await squareOf(page, "Chess", "e4").evaluate((button: HTMLButtonElement) => {
      button.click()
      return button.firstElementChild!.getAnimations().length
    })
    expect(sliding).toBe(1)
  })
})

test("in checkers, a capture is a choice, and a piece that has captured may go on or stop", async ({ page }) => {
  await openBoard(page, "Checkers")
  const status = room(page, "Checkers").getByRole("status")
  await play(page, "Checkers", "a3b4 b6a5 b2a3 a7b6 b4c5")
  await expect(status).toHaveText("Moon's turn.")
  await expect(squareOf(page, "Checkers", "h6")).toBeEnabled() // Moon may step instead of capturing
  await play(page, "Checkers", "b6d4")
  await expect(status).toHaveText("Moon can capture again, or stop.")
  await expect(squareOf(page, "Checkers", "h6")).toBeDisabled()
  await expect(squareOf(page, "Checkers", "d4")).toHaveAccessibleName("d4: Moon's man, stop here")
  await page.screenshot({ path: "test-results/checkers.png" })
  await squareOf(page, "Checkers", "d4").click()
  await expect(status).toHaveText("Star's turn.")
  await expect(squareOf(page, "Checkers", "d4")).toHaveAccessibleName("d4: Moon's man")
})

/** The color of the frame drawn over the edge of the chess board, if there is one. */
const frameOf = (page: Page) =>
  room(page, "Chess")
    .locator(".squares")
    .evaluate((board) => {
      const frame = getComputedStyle(board, "::after")
      return frame.content === "none" ? "none" : frame.borderTopColor
    })

test("the status and the board's frame take the color of the player whose turn it is", async ({ page }) => {
  await openBoard(page, "Chess")
  const status = room(page, "Chess").getByRole("status")
  await expect(status).toHaveCSS("background-color", STAR_COLOR)
  await expect.poll(() => frameOf(page)).toBe(STAR_COLOR)
  await play(page, "Chess", "f2f3")
  await expect(status).toHaveCSS("background-color", MOON_COLOR)
  await expect.poll(() => frameOf(page)).toBe(MOON_COLOR)
  await play(page, "Chess", "e7e5 g2g4 d8h4")
  await expect(status).toHaveText("Checkmate! Moon wins!")
  await expect(status).toHaveCSS("background-color", "rgba(0, 0, 0, 0)") // nobody's turn
  await expect.poll(() => frameOf(page)).toBe("none")
})

test("the pieces that can move stand higher than the rest", async ({ page }) => {
  await openBoard(page, "Checkers")
  const raised = (name: string) => squareOf(page, "Checkers", name).locator("svg")
  await expect(raised("c3")).toHaveCSS("translate", "0px -3px")
  await expect(raised("b2")).toHaveCSS("translate", "none") // Star's, but blocked
  await expect(raised("b6")).toHaveCSS("translate", "none") // Moon's
  await play(page, "Checkers", "a3b4 b6a5 b2a3 a7b6 b4c5 b6d4")
  await expect(raised("d4")).toHaveCSS("translate", "0px -3px") // it has captured, and may stop
  await expect(raised("e7")).toHaveCSS("translate", "none") // only that piece goes on
})

for (const game of ["Chess", "Checkers"] as const)
  for (const [width, height] of [
    [360, 640],
    [740, 360],
  ] as const) {
    test(`the whole board of ${game} fits and is easy to tap at ${width}x${height}`, async ({ page }) => {
      await openBoard(page, game)
      await page.setViewportSize({ width, height })
      await page.screenshot({ path: `test-results/${game.toLowerCase()}-${width}.png` })
      await expect(room(page, game).getByRole("button")).toHaveCount(68) // the squares, and four below the rules
      await expectInReach(room(page, game), width, height)
    })
  }

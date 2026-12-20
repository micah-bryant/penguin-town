import type { Browser, Page } from "@playwright/test"
import { expect, test, waitForGame } from "./fixtures"
import { arrivedIn, room, selected, storeIsland } from "./parts"
import { onScreen } from "./tiles"

// Two phones on the same Wi-Fi, played by two browser windows that share nothing but the network: they really connect,
// directly. The tests run without the internet, and then a browser only tells a page its addresses if the page may use
// the microphone, as a phone on Wi-Fi does anyway. So both windows may, though the game never asks for it.

/** A second phone, which fails the test on any error in its browser, as the first one's page does. */
async function otherPhone(browser: Browser, baseURL: string) {
  const context = await browser.newContext({ baseURL, permissions: ["microphone"] })
  const page = await context.newPage()
  const problems: string[] = []
  page.on("pageerror", (error) => problems.push(String(error)))
  page.on("console", (message) => {
    if (message.type() === "error") problems.push(message.text())
  })
  return { page, problems, close: () => context.close() }
}

/**
 * Invites the other phone from a game that is open on the first, and answers as the second. The first phone's camera
 * opening the reply's link is played by a new tab.
 */
async function pair(host: Page, guest: Page, game: string) {
  await room(host, game).getByRole("button", { name: "Play on two phones" }).click()
  const invitation = await room(host, game).getByRole("textbox", { name: "link", includeHidden: true }).inputValue()
  expect(invitation).toContain("#game=")

  await guest.goto(invitation)
  await waitForGame(guest)
  expect(new URL(guest.url()).hash).toBe("") // taken off, so that reloading doesn't answer it again
  const reply = await room(guest, game).getByRole("textbox", { name: "reply", includeHidden: true }).inputValue()

  const camera = await host.context().newPage()
  await camera.goto(reply)
  await expect(camera.getByText("Done. Go back to the game.")).toBeVisible()
  await camera.close()
  await expect(room(host, game).getByRole("status")).toContainText("You play Star.")
  await expect(room(guest, game).getByRole("status")).toContainText("You play Moon.")
}

const square = (page: Page, name: string) => room(page, "Chess").getByRole("button", { name: new RegExp(`^${name}:`) })
const cup = (page: Page, player: "Star" | "Moon", number: number) =>
  room(page, "Mancala").getByRole("button", { name: `${player}'s cup ${number}:` })

async function goInside(page: Page, type: "coffeeShop", upstairs = false) {
  await page.context().grantPermissions(["microphone"])
  await storeIsland(page, [{ type, x: 22, z: 22, rotation: 0 }])
  await page.goto("")
  await page.mouse.click(...onScreen(page, 22.5, 22.5, 0.4))
  await selected(page).getByRole("button", { name: "Go inside" }).click()
  if (!upstairs) return
  await page.getByRole("button", { name: "Go upstairs" }).click()
  await arrivedIn(page, "Book Room")
}

test("two phones play chess: each moves only its own pieces, sees the other's, and Moon's board is turned", async ({
  page: host,
  browser,
  baseURL,
}) => {
  const phone = await otherPhone(browser, baseURL!)
  const guest = phone.page
  await goInside(host, "coffeeShop")
  await host.getByRole("button", { name: "Play Chess" }).click()
  await pair(host, guest, "Chess")

  await expect(square(guest, "e7")).toBeDisabled() // Star starts
  await expect(room(guest, "Chess").getByRole("button", { name: "Undo" })).toBeHidden()
  // Turned toward Moon: Moon's pieces at the bottom, and the h column on the left.
  const [a1, h8] = [await square(guest, "a1").boundingBox(), await square(guest, "h8").boundingBox()]
  expect(a1!.y).toBeLessThan(h8!.y)
  expect(a1!.x).toBeGreaterThan(h8!.x)

  await square(host, "e2").click()
  await square(host, "e4").click()
  await expect(square(guest, "e4")).toHaveAccessibleName("e4: Star's pawn")
  await expect(square(host, "d2")).toBeDisabled() // now it's Moon's turn
  await square(guest, "e7").click()
  await square(guest, "e5").click()
  await expect(square(host, "e5")).toHaveAccessibleName("e5: Moon's pawn")

  await room(guest, "Chess").getByRole("button", { name: "New game" }).click()
  await expect(square(host, "e4")).toHaveAccessibleName("e4: empty")
  await expect(room(host, "Chess").getByRole("status")).toContainText("Moon's turn.") // the other player starts
  await expect(square(host, "e2")).toBeDisabled()

  await room(guest, "Chess").getByRole("button", { name: "Stop playing on two phones" }).click()
  await expect(room(host, "Chess").getByRole("status")).toContainText("The other phone has left.")
  await expect(room(host, "Chess").getByRole("button", { name: "Undo" })).toBeVisible() // one phone again
  await expect(square(host, "e7")).toBeEnabled()
  await host.screenshot({ path: "test-results/two-phones-host.png" })
  expect(phone.problems).toEqual([])
  await phone.close()
})

test("two phones play Mancala, and the beans the other phone sowed arrive", async ({
  page: host,
  browser,
  baseURL,
}) => {
  const phone = await otherPhone(browser, baseURL!)
  const guest = phone.page
  await goInside(host, "coffeeShop", true)
  await host.getByRole("button", { name: "Play Mancala" }).click()
  await pair(host, guest, "Mancala")

  await expect(cup(guest, "Moon", 1)).toBeDisabled()
  await cup(host, "Star", 1).click()
  await expect(cup(guest, "Star", 1)).toHaveAccessibleName("Star's cup 1: 0 beans")
  await expect(cup(guest, "Moon", 1)).toBeEnabled()
  await cup(guest, "Moon", 1).click()
  await expect(cup(host, "Moon", 1)).toHaveAccessibleName("Moon's cup 1: 0 beans")
  await guest.screenshot({ path: "test-results/two-phones-guest.png" })
  expect(phone.problems).toEqual([])
  await phone.close()
})

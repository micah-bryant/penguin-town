import type { Browser, Page } from "@playwright/test"
import { expect, test, waitForGame } from "./fixtures"
import { createMailbox, loseMailbox } from "./mailbox"
import { arrivedIn, goInside, room } from "./parts"

// Two phones on the same Wi-Fi, played by two browser windows that share nothing but the network: they really connect,
// directly. The tests run without the internet, and then a browser only tells a page its addresses if the page may use
// the microphone. (A phone on Wi-Fi, which has a way out, is told them anyway.) So both windows may use it, though the
// game never asks for it.

// Each test draws two whole pages at once, which on a slow machine takes up to twice the usual time limit.
test.slow()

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

/** What the invited phone presses first. */
const playButton = (page: Page, game: string) => room(page, game).getByRole("button", { name: "Play", exact: true })

/**
 * Invites the other phone from a game that is open on the first, and answers as the second. The reply comes back as
 * the first phone's camera brings it, in a new tab, or pasted, because the mailbox can't be reached.
 */
async function pair(host: Page, guest: Page, game: string, how: "camera" | "paste") {
  for (const phone of [host, guest]) await loseMailbox(phone.context())
  await room(host, game).getByRole("button", { name: "Play on two phones" }).click()
  const invitation = await room(host, game).getByRole("textbox", { name: "link", includeHidden: true }).inputValue()
  expect(invitation).toContain("#game=")

  await guest.goto(invitation)
  await waitForGame(guest)
  expect(new URL(guest.url()).hash).toBe("") // taken off, so that reloading doesn't answer it again
  await playButton(guest, game).click()
  const reply = await room(guest, game).getByRole("textbox", { name: "reply", includeHidden: true }).inputValue()

  if (how === "camera") {
    const camera = await host.context().newPage()
    await camera.goto(reply)
    await expect(camera.getByText(/go back to the game/i)).toBeVisible() // taken at once or a little later
    await camera.close()
  } else {
    await room(host, game).getByText("No camera? Paste the reply").click()
    await room(host, game).getByRole("textbox", { name: "Reply" }).fill(reply)
    await room(host, game).getByRole("button", { name: "Connect" }).click()
  }
  await expect(room(host, game).getByRole("status")).toContainText("You play Star, so it's your turn!") // the phone that invited starts
  await expect(room(guest, game).getByRole("status")).toContainText("You play Moon.")
}

const square = (page: Page, name: string) => room(page, "Chess").getByRole("button", { name: new RegExp(`^${name}:`) })
const cup = (page: Page, player: "Star" | "Moon", number: number) =>
  room(page, "Mancala").getByRole("button", { name: `${player}'s cup ${number}:` })
const enabledCup = (page: Page) => room(page, "Mancala").locator(".cups button:enabled").first()
const storeX = async (page: Page, player: "Star" | "Moon") =>
  (await room(page, "Mancala")
    .getByRole("img", { name: `${player}'s store` })
    .boundingBox())!.x

async function goIntoCoffeeShop(page: Page, upstairs = false) {
  await page.context().grantPermissions(["microphone"])
  await page.goto("")
  await goInside(page, "Coffee Shop")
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
  try {
    await goIntoCoffeeShop(host)
    await host.getByRole("button", { name: "Play Chess" }).click()
    await pair(host, guest, "Chess", "camera")

    await expect(square(guest, "e7")).toBeDisabled() // Star starts
    await expect(room(host, "Chess").getByRole("button", { name: "New game" })).toBeEnabled()
    await expect(room(guest, "Chess").getByRole("button", { name: "Undo" })).toBeHidden()
    // Turned toward Moon: Moon's pieces at the bottom, and the h column on the left.
    const [a1, h8] = [await square(guest, "a1").boundingBox(), await square(guest, "h8").boundingBox()]
    expect(a1!.y).toBeLessThan(h8!.y)
    expect(a1!.x).toBeGreaterThan(h8!.x)

    await square(host, "e2").click()
    await square(host, "e4").click()
    await expect(square(guest, "e4")).toHaveAccessibleName("e4: Star's pawn")
    await expect(square(host, "d2")).toBeDisabled() // now it's Moon's turn
    await expect(room(guest, "Chess").getByRole("status")).toHaveText("Moon's turn. You play Moon, so it's your turn!")
    await expect(room(host, "Chess").getByRole("status")).toHaveText("Moon's turn. You play Star.")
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
  } finally {
    await phone.close()
  }
})

test("two phones play Mancala: a reply pasted by hand, going again, and the first phone leaving", async ({
  page: host,
  browser,
  baseURL,
}) => {
  const phone = await otherPhone(browser, baseURL!)
  const guest = phone.page
  try {
    await goIntoCoffeeShop(host, true)
    await host.getByRole("button", { name: "Play Mancala" }).click()
    await pair(host, guest, "Mancala", "paste")
    expect(await storeX(guest, "Moon")).toBeGreaterThan(await storeX(guest, "Star")) // Moon's side toward Moon
    expect(await storeX(host, "Moon")).toBeLessThan(await storeX(host, "Star"))

    await expect(cup(guest, "Moon", 1)).toBeDisabled()
    await cup(host, "Star", 3).click() // its last bean ends in Star's store
    await expect(room(guest, "Mancala").getByRole("status")).toContainText("Star goes again.")
    await expect(cup(guest, "Moon", 1)).toBeDisabled()
    await cup(host, "Star", 1).click()
    await expect(cup(guest, "Star", 1)).toHaveAccessibleName("Star's cup 1: 0 beans")
    await cup(guest, "Moon", 1).click()
    await expect(cup(host, "Moon", 1)).toHaveAccessibleName("Moon's cup 1: 0 beans")
    await guest.screenshot({ path: "test-results/two-phones-guest.png" })

    // Star plays until it is Moon's turn, and Moon's phone has the keyboard on a cup when Star's phone leaves.
    // Star may go again, so each move is followed until it reaches Moon's phone.
    const beans = () =>
      room(guest, "Mancala")
        .locator(".cups button")
        .evaluateAll((all) => all.map((b) => b.ariaLabel))
    while ((await enabledCup(guest).count()) === 0) {
      const before = await beans()
      await enabledCup(host).click()
      await expect.poll(beans).not.toEqual(before)
    }
    await enabledCup(guest).focus()
    const focused = await enabledCup(guest).getAttribute("aria-label")

    await room(host, "Mancala").getByRole("button", { name: "Stop playing on two phones" }).click()
    await expect(room(guest, "Mancala").getByRole("status")).toContainText("The other phone has left.")
    await expect(room(guest, "Mancala").getByRole("button", { name: "Undo" })).toBeVisible()
    expect(await storeX(guest, "Moon")).toBeLessThan(await storeX(guest, "Star")) // turned back
    await expect(guest.locator(":focus")).toHaveAttribute("aria-label", focused!) // the board kept the keyboard
    expect(phone.problems).toEqual([])
  } finally {
    await phone.close()
  }
})

test("one scan connects two phones, and somebody else who opens the invitation doesn't come between them", async ({
  page: host,
  browser,
  baseURL,
}) => {
  const mailbox = createMailbox()
  const phone = await otherPhone(browser, baseURL!)
  const late = await otherPhone(browser, baseURL!)
  const guest = phone.page
  try {
    for (const page of [host, guest, late.page]) await mailbox.serve(page.context())
    await goIntoCoffeeShop(host)
    await host.getByRole("button", { name: "Play Chess" }).click()
    expect(mailbox.asked).toEqual([]) // nothing before somebody wants to connect

    await room(host, "Chess").getByRole("button", { name: "Play on two phones" }).click()
    const link = room(host, "Chess").getByRole("textbox", { name: "link", includeHidden: true })
    const invitation = await link.inputValue()
    await expect.poll(() => mailbox.asked.length).toBeGreaterThan(0)
    await guest.goto(invitation)
    await expect(room(guest, "Chess").getByText("Another phone invites you to play Chess.")).toBeVisible()
    await expect(playButton(guest, "Chess")).toBeFocused()
    await expect(playButton(guest, "Chess")).toHaveAccessibleDescription(/invites you/)
    await waitForGame(guest)
    expect(mailbox.asked.filter(({ method }) => method === "POST")).toEqual([]) // opening the link answers nothing
    await playButton(guest, "Chess").click()
    await expect(room(host, "Chess").getByRole("status")).toContainText("You play Star, so it's your turn!")
    await expect(room(guest, "Chess").getByRole("status")).toContainText("You play Moon.")

    await late.page.goto(invitation)
    await playButton(late.page, "Chess").click()
    await expect(room(late.page, "Chess").getByRole("img", { name: "QR code" })).toBeVisible() // its reply isn't taken
    await square(host, "e2").click()
    await square(host, "e4").click()
    await expect(square(guest, "e4")).toHaveAccessibleName("e4: Star's pawn")

    // Opened again in the same tab, where only the end of the address changes.
    await late.page.evaluate((address) => location.assign(address), invitation)
    await expect(playButton(late.page, "Chess")).toBeVisible()

    // The mailbox only ever learns one name, which says nothing.
    const secret = new URLSearchParams(new URL(invitation).hash.slice(1)).get("key")!
    expect(new Set(mailbox.asked.map(({ url }) => url)).size).toBe(1)
    expect(mailbox.asked[0]!.url).not.toContain(secret)
    expect([...phone.problems, ...late.problems]).toEqual([])
  } finally {
    await phone.close()
    await late.close()
  }
})

test("an invitation ends when the game is closed, and when a reply is taken", async ({ page }) => {
  const mailbox = createMailbox()
  await mailbox.serve(page.context())
  await goIntoCoffeeShop(page)
  await page.getByRole("button", { name: "Play Chess" }).click()
  await room(page, "Chess").getByRole("button", { name: "Play on two phones" }).click()
  await expect.poll(() => mailbox.asked.length).toBe(1)
  // Coming back to the page makes it ask anew at once, if it is still asking.
  const comeBack = () => page.evaluate(() => document.dispatchEvent(new Event("visibilitychange")))
  await comeBack()
  await expect.poll(() => mailbox.asked.length, { timeout: 15_000 }).toBe(2) // before the mailbox's 25 seconds are over
  await room(page, "Chess").getByRole("button", { name: "Close" }).click()
  await page.getByRole("button", { name: "Play Chess" }).click()
  await expect(square(page, "e2")).toBeEnabled()
  await comeBack()
  // The next to ask is a new invitation, with a name of its own.
  await room(page, "Chess").getByRole("button", { name: "Play on two phones" }).click()
  await expect.poll(() => mailbox.asked.length).toBe(3)
  expect(new Set(mailbox.asked.map(({ url }) => url)).size).toBe(2)

  // An invitation takes one reply, and then there is nothing left to scan. This reply is from nobody.
  const link = await room(page, "Chess").getByRole("textbox", { name: "link", includeHidden: true }).inputValue()
  await room(page, "Chess").getByText("No camera? Paste the reply").click()
  const nobody = new URLSearchParams(new URL(link).hash.slice(1)).get("join")!
  await room(page, "Chess").getByRole("textbox", { name: "Reply" }).fill(nobody)
  await room(page, "Chess").getByRole("button", { name: "Connect" }).click()
  await expect(room(page, "Chess").getByText("Connecting…")).toBeVisible()
  await expect(room(page, "Chess").getByRole("img", { name: "QR code" })).toHaveCount(0)
})

test("the page for a reply says what to do when the game doesn't take it, or the code is broken", async ({ page }) => {
  await page.goto("pair.html#reply=broken")
  await expect(page.getByText("That code isn't complete. Copy all of it and try again.")).toBeVisible()
  await page.goto("pair.html")
  await expect(page.getByText(/passes on a reply from another phone/)).toBeVisible()
})

import type { Page } from "@playwright/test"
import { expect, test } from "./fixtures"
import { arrivedIn, keptObjects, room, selected, storeIsland } from "./parts"
import { onScreen } from "./tiles"

// A Dark Room, by Doublespeak Games, at the boiler below the Night Club: its own files, in a sandbox.

const NIGHT_CLUB = { type: "nightClub", x: 21, z: 21, rotation: 0 } as const

/** A Dark Room asks a new player about sound after 3 seconds, over whatever is open: the tests have been asked. */
const answerSound = (page: Page) =>
  page.addInitScript(() => {
    if (window === window.top)
      localStorage["penguin-town:a-dark-room:gameState"] ??= '{"playStats":{"audioAlertShown":true}}'
  })

/** Goes down to the Boiler Room and opens the game from the button at the top, or from the boiler's fire. */
async function openGame(page: Page, from: "button" | "boiler" = "button") {
  await page.mouse.click(...onScreen(page, 21, 21, 0.4))
  await selected(page).getByRole("button", { name: "Go inside" }).click()
  await page.getByRole("button", { name: "A hollow speaker?" }).click()
  await arrivedIn(page, "Boiler Room")
  if (from === "button") await page.getByRole("button", { name: "Play A Dark Room" }).click()
  else await page.locator('.door[style*="translate"]:not([hidden])', { hasText: "Play A Dark Room" }).click()
  return room(page, "A Dark Room").frameLocator("iframe")
}

/** Penguin Town's title, if a page in it can reach it. */
function reachParent() {
  try {
    return window.parent.document.title
  } catch {
    return "blocked"
  }
}

/** What the game has saved, as Penguin Town keeps it. */
const savedFire = (page: Page) =>
  page.evaluate(() => JSON.parse(localStorage["penguin-town:a-dark-room:gameState"] ?? "{}").game?.fire?.value)

/** The keys Penguin Town keeps for the game, in order. */
const keptGameKeys = (page: Page) =>
  page.evaluate(() =>
    Object.keys(localStorage)
      .filter((key) => key.includes("a-dark-room"))
      .toSorted(),
  )

test("the game starts in the dark, keeps its fire through a reload, and asks for nothing from other sites", async ({
  page,
  baseURL,
}) => {
  const elsewhere: string[] = []
  page.on("request", (request) => {
    if (new URL(request.url()).origin !== new URL(baseURL!).origin) elsewhere.push(request.url())
  })
  await storeIsland(page, [NIGHT_CLUB])
  await answerSound(page)
  await page.goto("")
  let game = await openGame(page, "boiler")
  await game.getByText("light fire").click()
  await expect(game.getByText("stoke fire")).toBeVisible()
  await expect.poll(() => savedFire(page)).toBeGreaterThan(0)
  await page.screenshot({ path: "test-results/a-dark-room.png" })

  await page.reload()
  game = await openGame(page)
  await expect(game.getByText("stoke fire")).toBeVisible() // still burning
  expect(elsewhere).toEqual([])
  await game.getByText("stoke fire").press("Escape") // with the game's page in charge of the keys
  await expect(room(page, "A Dark Room")).toBeHidden()
})

test("the game's page can't reach Penguin Town, and restarting it clears only its own saves", async ({ page }) => {
  await storeIsland(page, [NIGHT_CLUB])
  await answerSound(page)
  await page.goto("")
  const game = await openGame(page)
  await game.getByText("light fire").click()
  await expect.poll(() => savedFire(page)).toBeGreaterThan(0)

  const frame = page.frames().find((each) => each.url().includes("a-dark-room"))!
  expect(await frame.evaluate(reachParent)).toBe("blocked")
  // Code that a pasted save runs in the game can only store what the game stores, and not too much of it, and a
  // message without the ticket Penguin Town gave the game is refused.
  await frame.evaluate(() => {
    localStorage.other = "x"
    localStorage.lang = "x".repeat(200_001)
    window.parent.postMessage({ kind: "set", key: "gameState", value: "{}" }, "*")
    localStorage.lang = "en" // arrives after the others: one window's messages keep their order
  })
  await expect.poll(() => page.evaluate(() => localStorage["penguin-town:a-dark-room:lang"])).toBe("en")
  expect(await savedFire(page)).toBeGreaterThan(0)
  expect(await keptGameKeys(page)).toEqual(["penguin-town:a-dark-room:gameState", "penguin-town:a-dark-room:lang"])
  await game.getByText("restart.").click()
  await game.getByText("yes", { exact: true }).click()
  await expect(game.getByText("light fire")).toBeVisible() // a new game, after the page reloads itself
  await expect.poll(() => savedFire(page)).toBe(0) // dead
  expect(await keptObjects(page)).toEqual([NIGHT_CLUB]) // the island is still there
  expect(await keptGameKeys(page)).toEqual(["penguin-town:a-dark-room:gameState"])
})

test("the game is in the language it was last played in", async ({ page }) => {
  await storeIsland(page, [NIGHT_CLUB])
  await answerSound(page)
  await page.addInitScript(() => {
    if (window === window.top) localStorage["penguin-town:a-dark-room:lang"] = "fr"
  })
  await page.goto("")
  const game = await openGame(page)
  await expect(game.getByText("allumer le feu")).toBeVisible()
})

test("sounds the player turned on pause while the game is closed, as the island has none", async ({ page }) => {
  await storeIsland(page, [NIGHT_CLUB])
  await page.goto("")
  const game = await openGame(page)
  await game.getByText("enable audio").click() // the game's question, 3 seconds into a new game
  await game.getByText("light fire").click()
  const frame = page.frames().find((each) => each.url().includes("a-dark-room"))!
  const sounds = () => frame.evaluate(() => (window as any).AudioEngine["_audioContext"].state)
  await expect.poll(sounds).toBe("running")
  await room(page, "A Dark Room").getByRole("button", { name: "Close" }).click()
  await expect.poll(sounds).toBe("suspended")
  await page.getByRole("button", { name: "Play A Dark Room" }).click()
  await expect.poll(sounds).toBe("running")
})

test("a save copied out of the game and pasted back in brings that game back", async ({ page }) => {
  await storeIsland(page, [NIGHT_CLUB])
  await answerSound(page)
  await page.goto("")
  const game = await openGame(page)
  await game.getByText("light fire").click()
  await game.getByText("save.").click()
  await game.getByText("export", { exact: true }).click()
  const code = await game.locator("textarea").inputValue()
  await game.getByText("got it").click()
  await game.getByText("restart.").click()
  await game.getByText("yes", { exact: true }).click()
  await expect(game.getByText("light fire")).toBeVisible() // a new game
  await game.getByText("disable audio").click() // restarting cleared the answer, so the game asks again

  await game.getByText("save.").click()
  await game.getByText("import", { exact: true }).click()
  await game.getByText("yes", { exact: true }).click()
  await game.locator("textarea").fill(code)
  await game.getByText("import", { exact: true }).click()
  await expect(game.getByText("stoke fire")).toBeVisible() // after the page reloads itself
  await expect.poll(() => savedFire(page)).toBeGreaterThan(0)
})

import type { Page } from "@playwright/test"
import { expect, test } from "./fixtures"

/** Open sea in the south-east corner, where only falling snow can change the picture. */
const seaPicture = (page: Page) => page.screenshot({ clip: { x: 1060, y: 590, width: 210, height: 120 } })

test("snow falls over the island", async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "no-preference" })
  await page.goto("")
  await page.screenshot({ path: "test-results/life.png" })
  const before = await seaPicture(page)
  await expect.poll(async () => (await seaPicture(page)).equals(before)).toBe(false)
})

test("nothing moves by itself when the player prefers less motion", async ({ page }) => {
  await page.clock.install({ time: "2026-12-20T12:00:00" })
  await page.goto("")
  await page.clock.pauseAt("2026-12-20T13:00:00") // so that the Snow Forts' clock stays at one minute
  await page.clock.fastForward(1000) // enough to draw the first picture
  const before = await page.screenshot()
  await page.clock.fastForward(10_000)
  expect((await page.screenshot()).equals(before)).toBe(true)
})

import { readFile } from "node:fs/promises"
import type { Page } from "@playwright/test"
import { expect, test, waitForGame } from "./fixtures"
import { hud, selected, storeIsland } from "./parts"
import { MAX_SAVE_BYTES } from "../../src/sim/save"
import { onScreen } from "./tiles"

const dialog = (page: Page) => page.getByRole("dialog", { name: "Your island" })
const openMenu = (page: Page) => hud(page).getByRole("button", { name: "Island menu" }).click()
const press = (page: Page, name: string) => dialog(page).getByRole("button", { name }).click()

async function buildShop(page: Page) {
  await page.getByRole("button", { name: "Coffee Shop" }).click()
  await page.mouse.click(...onScreen(page, 16, 16))
  await page.keyboard.press("Escape")
  await expect(hud(page)).toContainText("+38/min")
}

async function upload(page: Page, name: string, text: string) {
  const choosing = page.waitForEvent("filechooser")
  await press(page, "Upload save")
  await (await choosing).setFiles({ name, mimeType: "application/json", buffer: Buffer.from(text) })
}

async function expectShop(page: Page) {
  await expect(hud(page)).toContainText("+38/min")
  await page.mouse.click(...onScreen(page, 16, 16))
  await expect(selected(page)).toContainText("Coffee Shop")
}

test("an island survives a reload, a download, starting over and an upload", async ({ page }) => {
  await page.goto("")
  await buildShop(page)
  await page.reload()
  await expectShop(page)

  await openMenu(page)
  const downloading = page.waitForEvent("download")
  await press(page, "Download save")
  const file = await downloading
  expect(file.suggestedFilename()).toMatch(/^penguin-island-\d{4}-\d\d-\d\d\.json$/)
  const text = await readFile(await file.path(), "utf8")

  await press(page, "New island")
  await press(page, "Keep my island")
  await press(page, "New island")
  await press(page, "Erase and start over")
  await expect(hud(page)).toContainText("500 coins")
  await expect(selected(page)).toBeHidden()
  await page.reload()
  await expect(hud(page)).toContainText("+0/min")

  await openMenu(page)
  await upload(page, "island.json", text)
  await expect(dialog(page)).toBeHidden()
  await expectShop(page)
})

test("a broken upload is explained and changes nothing", async ({ page }) => {
  await page.goto("")
  await buildShop(page)
  await openMenu(page)
  await upload(page, "photo.json", "not a save")
  await expect(dialog(page).getByRole("alert")).toContainText("isn't a Penguin Tycoon save file")
  const object = { type: "igloo", x: 12, z: 12, rotation: 0, level: 1 }
  await upload(page, "overlap.json", JSON.stringify({ version: 2, coins: 1, objects: [object, object] }))
  await expect(dialog(page).getByRole("alert")).toContainText("damaged")
  const valid = JSON.stringify({ version: 2, coins: 1, objects: [object] })
  await upload(page, "big.json", valid.padEnd(MAX_SAVE_BYTES + 1))
  await expect(dialog(page).getByRole("alert")).toContainText("isn't a Penguin Tycoon save file")
  await page.screenshot({ path: "test-results/saves-problem.png" })
  await press(page, "Close")
  await expectShop(page)
})

test("starts fresh, says so and keeps a copy when the stored island is unreadable", async ({ page }) => {
  await storeIsland(page, "{broken")
  await page.goto("")
  await expect(page.getByRole("status")).toContainText("couldn't be opened")
  await expect(hud(page)).toContainText("500 coins")
  expect(await page.evaluate(() => localStorage["penguin-tycoon:unreadable"])).toBe("{broken")
  await page.getByRole("button", { name: "OK" }).click()
  await expect(page.getByRole("status")).toBeHidden()
})

test("warns when the browser can't keep the island", async ({ page }) => {
  await page.addInitScript(() => {
    Storage.prototype.setItem = () => {
      throw new Error("full")
    }
  })
  await page.goto("")
  await expect(page.getByRole("status")).toContainText("won't keep your island")
})

test("only the newest tab saves, until another one is told to start over", async ({ page, context }) => {
  await page.goto("")
  await buildShop(page)
  const newer = await context.newPage()
  await newer.goto("")
  await waitForGame(newer)
  await expect(hud(newer)).toContainText("+38/min") // built moments ago in the older tab
  await expect(page.getByRole("status")).toContainText("open in another tab")

  await page.mouse.click(...onScreen(page, 16, 16))
  await selected(page).getByRole("button", { name: "Sell" }).click()
  await expect(selected(page)).toBeHidden()
  expect(await page.evaluate(() => localStorage["penguin-tycoon:island"])).toContain("coffeeShop")

  await openMenu(page)
  await press(page, "New island")
  await press(page, "Erase and start over")
  await expect(newer.getByRole("status")).toContainText("open in another tab")
  await newer.close()
  await page.reload()
  await expect(hud(page)).toContainText("+0/min")
})

test("coins earned without drawing, as in a hidden tab, are saved", async ({ page }) => {
  await page.goto("")
  await buildShop(page)
  const savedCoins = () =>
    page.evaluate(() => {
      window.dispatchEvent(new Event("pagehide"))
      return JSON.parse(localStorage["penguin-tycoon:island"]).coins as number
    })
  await page.evaluate(() => (window.requestAnimationFrame = () => 0))
  const before = await savedCoins()
  await expect.poll(savedCoins).toBeGreaterThan(before + 1)
})

test("keys pressed in the dialog leave the game alone", async ({ page }) => {
  await page.goto("")
  await page.getByRole("button", { name: "Pizza Parlor" }).click()
  await openMenu(page)
  await page.keyboard.press("Escape")
  await expect(dialog(page)).toBeHidden()
  await expect(page.getByRole("region", { name: "Placing" })).toContainText("Pizza Parlor")
})

import { readFile } from "node:fs/promises"
import type { Page } from "@playwright/test"
import { expect, test } from "./fixtures"
import { onScreen } from "./tiles"

const hud = (page: Page) => page.getByRole("region", { name: "Island" })
const selected = (page: Page) => page.getByRole("region", { name: "Selected" })
const dialog = (page: Page) => page.getByRole("dialog", { name: "Your island" })
const openMenu = (page: Page) => hud(page).getByRole("button", { name: "Island menu" }).click()
const press = (page: Page, name: string) => dialog(page).getByRole("button", { name }).click()

async function buildShop(page: Page) {
  await page.getByRole("button", { name: "Coffee Shop" }).click()
  await page.mouse.click(...onScreen(page, 16, 16))
  await page.keyboard.press("Escape")
  await expect(hud(page)).toContainText("+29/min")
}

async function upload(page: Page, name: string, text: string) {
  const choosing = page.waitForEvent("filechooser")
  await press(page, "Upload save")
  await (await choosing).setFiles({ name, mimeType: "application/json", buffer: Buffer.from(text) })
}

async function expectShop(page: Page) {
  await expect(hud(page)).toContainText("+29/min")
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
  await upload(page, "big.json", " ".repeat(600_000))
  await expect(dialog(page).getByRole("alert")).toContainText("isn't a Penguin Tycoon save file")
  const object = { type: "igloo", x: 1, z: 1, rotation: 0, level: 1 }
  await upload(page, "overlap.json", JSON.stringify({ version: 1, coins: 1, objects: [object, object] }))
  await expect(dialog(page).getByRole("alert")).toContainText("damaged")
  await page.screenshot({ path: "test-results/saves-problem.png" })
  await press(page, "Close")
  await expectShop(page)
})

test("starts fresh, and says so, when the stored island is unreadable", async ({ page }) => {
  await page.goto("")
  await page.evaluate(() => {
    // Keep the game from saving over this as the page closes.
    Object.defineProperty(Storage.prototype, "setItem", { value: () => {} })
    localStorage["penguin-tycoon:island"] = "{broken"
  })
  await page.reload()
  await expect(page.getByRole("status")).toContainText("couldn't be opened")
  await expect(hud(page)).toContainText("500 coins")
})

test("an older tab stops saving once the island is open in a newer one", async ({ page, context }) => {
  await page.goto("")
  const newer = await context.newPage()
  await newer.goto("")
  await expect(page.getByRole("status")).toContainText("open in another tab")
  await buildShop(newer)
  await newer.reload()
  await page.close()
  await newer.reload()
  await expect(hud(newer)).toContainText("+29/min")
})

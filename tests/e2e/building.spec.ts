import type { Page } from "@playwright/test"
import { expect, test } from "./fixtures"
import { keptObjects, menuItem, selected, settledPicture } from "./parts"
import { AFLOAT_HEIGHT } from "../../src/render/placement"
import { onScreen } from "./tiles"

const clickTile = (page: Page, x: number, z: number) => page.mouse.click(...onScreen(page, x, z))

async function expectTile(page: Page, x: number, z: number, name: string | undefined) {
  await clickTile(page, x, z)
  if (name) await expect(selected(page)).toContainText(name)
  else await expect(selected(page)).toBeHidden()
}

test.beforeEach(async ({ page }) => {
  await page.goto("")
})

test("builds, selects, moves and removes", async ({ page }) => {
  await menuItem(page, "Igloo").click()
  await expect(menuItem(page, "Igloo")).toHaveAttribute("aria-pressed", "true")
  await clickTile(page, 10, 10)
  await page.mouse.move(...onScreen(page, 11, 10))
  await page.screenshot({ path: "test-results/building-blocked.png" })
  await clickTile(page, 11, 10) // overlaps, so nothing is built
  expect(await keptObjects(page)).toHaveLength(1)
  await page.mouse.move(...onScreen(page, 16, 12))
  await page.screenshot({ path: "test-results/building-allowed.png" })
  await clickTile(page, 16, 12) // still in hand, so another can be built
  expect(await keptObjects(page)).toHaveLength(2)
  await page.keyboard.press("Escape")
  await expect(menuItem(page, "Igloo")).toHaveAttribute("aria-pressed", "false")

  await expectTile(page, 10, 10, "Igloo")
  await selected(page).getByRole("button", { name: "Move", exact: true }).click()
  await clickTile(page, 20, 14)
  await expect(selected(page)).toContainText("Igloo")
  await page.screenshot({ path: "test-results/building-moved.png" })
  await expectTile(page, 10, 10, undefined)
  await expectTile(page, 20, 14, "Igloo")

  await selected(page).getByRole("button", { name: "Remove" }).click()
  await expect(selected(page)).toBeHidden()
  await expectTile(page, 20, 14, undefined)
})

test("R turns a building before it is placed", async ({ page }) => {
  await menuItem(page, "Pizza Parlor").click() // 3 wide, 2 deep
  await page.mouse.move(...onScreen(page, 12.25, 12.25))
  await page.keyboard.press("r")
  await clickTile(page, 12.25, 12.25)
  await page.keyboard.press("Escape")
  await expectTile(page, 12, 13, "Pizza Parlor")
  await expectTile(page, 11, 13, undefined) // would be covered if it hadn't turned
})

test("dragging paints an unbroken path and leaves the camera alone", async ({ page }) => {
  await menuItem(page, "Path").click()
  await page.mouse.move(...onScreen(page, 8, 8))
  await page.mouse.down()
  await page.mouse.move(...onScreen(page, 20, 14)) // one big jump
  await page.mouse.up()
  await page.keyboard.press("Escape")
  await page.screenshot({ path: "test-results/building-path.png" })
  for (const [x, z] of [
    [8, 8],
    [14, 11],
    [20, 14],
  ] as const)
    await expectTile(page, x, z, "Path")
})

test("pressing the chosen building again puts it away", async ({ page }) => {
  await menuItem(page, "Igloo").click()
  await menuItem(page, "Igloo").click()
  await expect(page.getByRole("region", { name: "Placing" })).toBeHidden()
  await clickTile(page, 14, 18)
  expect(await keptObjects(page)).toEqual([])
})

test("dragging with a building in hand moves the camera instead of building", async ({ page }) => {
  await menuItem(page, "Igloo").click()
  await page.mouse.move(640, 300)
  await page.mouse.down()
  await page.mouse.move(640, 340, { steps: 4 })
  await page.mouse.move(640, 300, { steps: 4 }) // back where it started, so it looks like a click
  await page.mouse.up()
  await page.keyboard.press("Escape")
  expect(await keptObjects(page)).toEqual([])
})

test("Escape cancels a move and puts the building back", async ({ page }) => {
  await menuItem(page, "Igloo").click()
  await clickTile(page, 10, 10)
  await page.keyboard.press("Escape")
  await expectTile(page, 10, 10, "Igloo")
  await selected(page).getByRole("button", { name: "Move", exact: true }).click()
  await page.mouse.move(...onScreen(page, 20, 10))
  await page.keyboard.press("Escape")
  await expectTile(page, 20, 10, undefined)
  await expectTile(page, 10, 10, "Igloo")
})

test("clicking a roof selects that building, not what is behind it", async ({ page }) => {
  await menuItem(page, "Pizza Parlor").click()
  await clickTile(page, 15, 15)
  await menuItem(page, "Igloo").click()
  await clickTile(page, 15, 11)
  await page.keyboard.press("Escape")
  await page.mouse.click(...onScreen(page, 15, 15, 2))
  await expect(selected(page)).toContainText("Pizza Parlor")
})

test("a path dragged over the sea stops at the edge and doesn't follow the shore", async ({ page }) => {
  await menuItem(page, "Path").click()
  await page.mouse.move(...onScreen(page, 24, 12))
  await page.mouse.down()
  await page.mouse.move(...onScreen(page, 28, 12), { steps: 4 })
  await page.mouse.move(...onScreen(page, 34, 12), { steps: 4 })
  await page.mouse.move(...onScreen(page, 34, 20), { steps: 8 })
  await page.mouse.move(...onScreen(page, 24, 20), { steps: 8 })
  await page.mouse.up()
  await page.keyboard.press("Escape")
  await page.screenshot({ path: "test-results/building-shore.png" })
  await expectTile(page, 26, 12, "Path")
  await expectTile(page, 29, 16, undefined)
  await expectTile(page, 28, 16, undefined)
  await expectTile(page, 24, 20, "Path")
})

test("the selection marker shows on a path surrounded by path", async ({ page }) => {
  await menuItem(page, "Path").click()
  for (const z of [14, 15, 16]) {
    await page.mouse.move(...onScreen(page, 14, z))
    await page.mouse.down()
    await page.mouse.move(...onScreen(page, 16, z))
    await page.mouse.up()
  }
  await page.keyboard.press("Escape")
  const [x, y] = onScreen(page, 15, 15)
  const middle = () => page.screenshot({ clip: { x: x - 3, y: y - 3, width: 6, height: 6 } })
  const plain = await settledPicture(middle)
  await clickTile(page, 15, 15)
  await expect(selected(page)).toContainText("Path")
  await expect.poll(async () => (await middle()).equals(plain)).toBe(false)
})

test("a landmark can only be built once, until it is removed", async ({ page }) => {
  await menuItem(page, "Coffee Shop").click()
  await clickTile(page, 12, 12)
  await expect(page.getByRole("region", { name: "Placing" })).toBeHidden()
  await expect(menuItem(page, "Coffee Shop")).toContainText("built")
  await expect(menuItem(page, "Coffee Shop")).toBeDisabled()
  await clickTile(page, 12, 12)
  await selected(page).getByRole("button", { name: "Remove" }).click()
  await expect(menuItem(page, "Coffee Shop")).toBeEnabled()
})

test("a lighthouse only goes by the sea", async ({ page }) => {
  await menuItem(page, "Lighthouse").click()
  await expect(page.getByRole("region", { name: "Placing" })).toContainText("by the sea")
  await clickTile(page, 15, 15)
  await expect(menuItem(page, "Lighthouse")).not.toContainText("built")
  await clickTile(page, 4, 17)
  await expect(menuItem(page, "Lighthouse")).toContainText("built")
  await page.screenshot({ path: "test-results/building-lighthouse.png" })
})

test("the iceberg only goes in the sea", async ({ page }) => {
  await menuItem(page, "Iceberg").click()
  await expect(page.getByRole("region", { name: "Placing" })).toContainText("in the sea")
  await clickTile(page, 15, 15)
  await expect(menuItem(page, "Iceberg")).not.toContainText("built")
  const inTheWater = onScreen(page, 26, 3.5, AFLOAT_HEIGHT)
  await page.mouse.click(...inTheWater)
  await expect(menuItem(page, "Iceberg")).toContainText("built")
  expect(await keptObjects(page)).toEqual([{ type: "iceberg", x: 24, z: 2, rotation: 0 }]) // right under the pointer
  await page.screenshot({ path: "test-results/building-iceberg.png" })
  await page.mouse.click(...inTheWater)
  await expect(selected(page)).toContainText("Iceberg")
})

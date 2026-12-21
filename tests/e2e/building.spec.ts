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
  await clickTile(page, 17, 17)
  await page.mouse.move(...onScreen(page, 18, 17))
  await page.screenshot({ path: "test-results/building-blocked.png" })
  await clickTile(page, 18, 17) // overlaps, so nothing is built
  expect(await keptObjects(page)).toHaveLength(1)
  await page.mouse.move(...onScreen(page, 23, 19))
  await page.screenshot({ path: "test-results/building-allowed.png" })
  await clickTile(page, 23, 19) // still in hand, so another can be built
  expect(await keptObjects(page)).toHaveLength(2)
  await page.keyboard.press("Escape")
  await expect(menuItem(page, "Igloo")).toHaveAttribute("aria-pressed", "false")

  await expectTile(page, 17, 17, "Igloo")
  await selected(page).getByRole("button", { name: "Move", exact: true }).click()
  await clickTile(page, 27, 21)
  await expect(selected(page)).toContainText("Igloo")
  await page.screenshot({ path: "test-results/building-moved.png" })
  await expectTile(page, 17, 17, undefined)
  await expectTile(page, 27, 21, "Igloo")

  await selected(page).getByRole("button", { name: "Remove" }).click()
  await expect(selected(page)).toBeHidden()
  await expectTile(page, 27, 21, undefined)
})

test("R turns a building before it is placed", async ({ page }) => {
  await menuItem(page, "Pizza Parlor").click() // 3 wide, 2 deep
  await page.mouse.move(...onScreen(page, 19.25, 19.25))
  await page.keyboard.press("r")
  await clickTile(page, 19.25, 19.25)
  await page.keyboard.press("Escape")
  await expectTile(page, 19, 20, "Pizza Parlor")
  await expectTile(page, 18, 20, undefined) // would be covered if it hadn't turned
})

test("dragging paints an unbroken path, saving once per pointer move, and leaves the camera alone", async ({
  page,
}) => {
  // Counts the island's saves, which follow each change.
  await page.evaluate(() => {
    const { setItem } = Storage.prototype
    Storage.prototype.setItem = function (key, value) {
      document.body.dataset.saves = String(Number(document.body.dataset.saves ?? 0) + 1)
      setItem.call(this, key, value)
    }
  })
  await menuItem(page, "Path").click()
  await page.mouse.move(...onScreen(page, 15, 15))
  await page.mouse.down()
  await page.mouse.move(...onScreen(page, 27, 21)) // one big jump
  await page.mouse.up()
  await expect(page.locator("body")).toHaveAttribute("data-saves", "2") // the press, and the jump
  await page.keyboard.press("Escape")
  await page.screenshot({ path: "test-results/building-path.png" })
  for (const [x, z] of [
    [15, 15],
    [21, 18],
    [27, 21],
  ] as const)
    await expectTile(page, x, z, "Path")
})

test("the hint says how to place what is in hand", async ({ page }) => {
  const placing = page.getByRole("region", { name: "Placing" })
  await menuItem(page, "Igloo").click()
  await expect(placing).toContainText("Igloo: click a spot to build there")
  await menuItem(page, "Path").click()
  await expect(placing).toContainText("Path: drag to draw")
})

test("pressing the chosen building again puts it away", async ({ page }) => {
  await menuItem(page, "Igloo").click()
  await menuItem(page, "Igloo").click()
  await expect(page.getByRole("region", { name: "Placing" })).toBeHidden()
  await clickTile(page, 21, 25)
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
  await clickTile(page, 17, 17)
  await page.keyboard.press("Escape")
  await expectTile(page, 17, 17, "Igloo")
  await selected(page).getByRole("button", { name: "Move", exact: true }).click()
  await page.mouse.move(...onScreen(page, 27, 17))
  await page.keyboard.press("Escape")
  await expectTile(page, 27, 17, undefined)
  await expectTile(page, 17, 17, "Igloo")
})

test("clicking a roof selects that building, not what is behind it", async ({ page }) => {
  await menuItem(page, "Pizza Parlor").click()
  await clickTile(page, 22, 22)
  await menuItem(page, "Igloo").click()
  await clickTile(page, 22, 18)
  await page.keyboard.press("Escape")
  await page.mouse.click(...onScreen(page, 22, 22, 2))
  await expect(selected(page)).toContainText("Pizza Parlor")
})

test("a path dragged over the sea stops at the edge and doesn't follow the shore", async ({ page }) => {
  await menuItem(page, "Path").click()
  await page.mouse.move(...onScreen(page, 37, 16))
  await page.mouse.down()
  await page.mouse.move(...onScreen(page, 41, 16), { steps: 4 })
  await page.mouse.move(...onScreen(page, 48, 16), { steps: 4 })
  await page.mouse.move(...onScreen(page, 48, 24), { steps: 8 })
  await page.mouse.move(...onScreen(page, 37, 24)) // straight from the sea to land
  await page.mouse.up()
  await page.keyboard.press("Escape")
  await page.screenshot({ path: "test-results/building-shore.png" })
  await expectTile(page, 39, 16, "Path")
  await expectTile(page, 42, 20, undefined)
  await expectTile(page, 41, 20, undefined)
  await expectTile(page, 37, 24, "Path")
})

test("the selection marker shows on a path surrounded by path", async ({ page }) => {
  await menuItem(page, "Path").click()
  for (const z of [21, 22, 23]) {
    await page.mouse.move(...onScreen(page, 21, z))
    await page.mouse.down()
    await page.mouse.move(...onScreen(page, 23, z))
    await page.mouse.up()
  }
  await page.keyboard.press("Escape")
  const [x, y] = onScreen(page, 22, 22)
  const middle = () => page.screenshot({ clip: { x: x - 3, y: y - 3, width: 6, height: 6 } })
  const plain = await settledPicture(middle)
  await clickTile(page, 22, 22)
  await expect(selected(page)).toContainText("Path")
  await expect.poll(async () => (await middle()).equals(plain)).toBe(false)
})

test("a landmark can only be built once, until it is removed", async ({ page }) => {
  await menuItem(page, "Coffee Shop").click()
  await clickTile(page, 19, 19)
  await expect(page.getByRole("region", { name: "Placing" })).toBeHidden()
  await expect(menuItem(page, "Coffee Shop")).toContainText("built")
  await expect(menuItem(page, "Coffee Shop")).toBeDisabled()
  await clickTile(page, 19, 19)
  await selected(page).getByRole("button", { name: "Remove" }).click()
  await expect(menuItem(page, "Coffee Shop")).toBeEnabled()
})

test("a lighthouse only goes by the sea", async ({ page }) => {
  await menuItem(page, "Lighthouse").click()
  await expect(page.getByRole("region", { name: "Placing" })).toContainText("by the sea")
  await clickTile(page, 22, 22)
  await expect(menuItem(page, "Lighthouse")).not.toContainText("built")
  await clickTile(page, 4, 21)
  await expect(menuItem(page, "Lighthouse")).toContainText("built")
  await page.screenshot({ path: "test-results/building-lighthouse.png" })
})

test("the iceberg only goes in the sea", async ({ page }) => {
  await menuItem(page, "Iceberg").click()
  await expect(page.getByRole("region", { name: "Placing" })).toContainText("in the sea")
  await clickTile(page, 22, 22)
  await expect(menuItem(page, "Iceberg")).not.toContainText("built")
  const inTheWater = onScreen(page, 40, 6.5, AFLOAT_HEIGHT)
  await page.mouse.click(...inTheWater)
  await expect(menuItem(page, "Iceberg")).toContainText("built")
  expect(await keptObjects(page)).toEqual([{ type: "iceberg", x: 38, z: 5, rotation: 0 }]) // right under the pointer
  await page.screenshot({ path: "test-results/building-iceberg.png" })
  await page.mouse.click(...inTheWater)
  await expect(selected(page)).toContainText("Iceberg")
})

test("the Dock turns its water to the sea and slides to the nearest spot on the shore, placed or moved", async ({
  page,
}) => {
  await menuItem(page, "Dock").click()
  const placing = page.getByRole("region", { name: "Placing" })
  await expect(placing).toContainText("on the shore")
  await expect(placing.getByRole("button", { name: "Rotate" })).toBeHidden() // the coast decides

  // Far from the sea it can't go, and R doesn't turn it: shown again in the same spot after R, it looks the same.
  const [x, y] = onScreen(page, 22, 22)
  const ghost = () => page.screenshot({ clip: { x: x - 150, y: y - 120, width: 300, height: 240 } })
  await page.mouse.move(x, y)
  const unturned = await settledPicture(ghost)
  await page.keyboard.press("r")
  await page.mouse.move(...onScreen(page, 25, 22))
  const aside = await settledPicture(ghost, unturned)
  await page.mouse.move(x, y)
  expect((await settledPicture(ghost, aside)).equals(unturned)).toBe(true)
  await page.mouse.click(x, y)
  await expect(menuItem(page, "Dock")).not.toContainText("built")

  // By the west coast, two tiles in from the sand: it slides out to the shore and turns to the west.
  const west = { x: 0, z: 21, rotation: 3 }
  await page.mouse.click(...onScreen(page, 4, 23))
  await expect(menuItem(page, "Dock")).toContainText("built")
  expect(await keptObjects(page)).toEqual([{ type: "dock", ...west }])
  await page.screenshot({ path: "test-results/building-dock.png" })

  await clickTile(page, 3, 22) // its back row, on the snow
  await selected(page).getByRole("button", { name: "Move", exact: true }).click()
  const north = { x: 23, z: 5, rotation: 2 }
  await clickTile(page, 24.5, 8) // clearly nearer that spot than the next one along
  await expect(selected(page)).toContainText("Dock")
  expect(await keptObjects(page)).toEqual([{ type: "dock", ...north }])
})

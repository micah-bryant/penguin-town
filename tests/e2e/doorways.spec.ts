import type { Page } from "@playwright/test"
import { catalogEntry, THING_TYPES } from "../../src/sim/catalog"
import { TOWN } from "../../src/sim/town"
import { expect, test } from "./fixtures"
import { arrivedIn, room, settledPicture, stopTime } from "./parts"
import { onScreen, snowBefore, standing } from "./tiles"

// The two ways into a building: the building itself on the island, and the list behind the Buildings button. Touch has
// tests of its own.

/** Nothing stands in front of it from where the view starts. */
const CLUB = standing("nightClub")
const list = (page: Page) => page.getByRole("dialog", { name: "Go inside" })
const buildingsButton = (page: Page) => page.getByRole("button", { name: "Buildings" })
const island = (page: Page) => settledPicture(() => page.locator("#view").screenshot())

test("clicking a building goes inside", async ({ page }) => {
  await page.goto("")
  await page.mouse.click(...onScreen(page, CLUB.x, CLUB.z, 0.4))
  await arrivedIn(page, "Night Club")
})

test("the pointer shows which building can be entered, up to its roof, and nothing beside it", async ({ page }) => {
  await page.goto("")
  const view = page.locator("#view")
  await page.mouse.move(...onScreen(page, CLUB.x, CLUB.z, 0.4))
  await expect(view).toHaveCSS("cursor", "pointer")
  await expect(view).toHaveAttribute("title", "Night Club")
  await page.mouse.move(...onScreen(page, ...snowBefore(CLUB)))
  await expect(view).toHaveCSS("cursor", "auto")
  await expect(view).toHaveAttribute("title", "")
  await page.mouse.move(...onScreen(page, CLUB.x, CLUB.z, 2)) // the ground there is behind the building
  await expect(view).toHaveAttribute("title", "Night Club")
})

test("the manhole in the Plaza leads down to the pool, and back out onto the island", async ({ page }) => {
  await page.goto("")
  const { x, z } = standing("manhole")
  await page.mouse.move(...onScreen(page, x, z))
  await expect(page.locator("#view")).toHaveAttribute("title", "Underground Pool")
  await page.mouse.click(...onScreen(page, x, z))
  await arrivedIn(page, "Underground Pool")
  await page.getByRole("button", { name: "Back to the island" }).click()
  await expect(room(page, "Underground Pool")).toBeHidden()
})

test("clicking snow or an outdoor place does nothing", async ({ page }) => {
  await page.goto("")
  await page.mouse.click(...onScreen(page, ...snowBefore(CLUB)))
  await expect(page.getByRole("dialog")).toHaveCount(0)
  for (const { type, x, z } of TOWN.filter((thing) => catalogEntry(thing.type).kind === "place")) {
    await page.mouse.click(...onScreen(page, x, z))
    await expect(page.getByRole("dialog"), type).toHaveCount(0)
  }
})

test("clicking a tree does nothing", async ({ page }) => {
  // The southernmost, since a click on a tree in front of a building goes into the building.
  const tree = TOWN.filter(({ type }) => type === "pineTree").toSorted((a, b) => b.z - a.z)[0]!
  await page.goto("")
  await page.mouse.click(...onScreen(page, tree.x, tree.z, 0.4))
  await expect(page.getByRole("dialog")).toHaveCount(0)
})

test("dragging from a building moves the view and doesn't go inside, and neither does the right button", async ({
  page,
}) => {
  await stopTime(page)
  await page.goto("")
  const start = await island(page)
  const [x, y] = onScreen(page, CLUB.x, CLUB.z, 0.4)
  await page.mouse.click(x, y, { button: "right" })
  await expect(page.getByRole("dialog")).toHaveCount(0)
  await page.mouse.move(x, y)
  await page.mouse.down()
  await page.mouse.move(x + 60, y, { steps: 4 }) // the building comes along, so it is still under the pointer
  await page.mouse.up()
  await expect(page.getByRole("dialog")).toHaveCount(0)
  expect((await island(page)).equals(start)).toBe(false)
  await page.mouse.click(x + 60, y)
  await arrivedIn(page, "Night Club")
})

test("dragging there and back, to where it started, doesn't go inside either", async ({ page }) => {
  await stopTime(page)
  await page.goto("")
  const [x, y] = onScreen(page, CLUB.x, CLUB.z, 0.4)
  await page.mouse.move(x, y)
  await page.mouse.down()
  const start = await island(page)
  await page.mouse.move(x + 60, y, { steps: 4 })
  expect((await island(page)).equals(start)).toBe(false)
  await page.mouse.move(x, y, { steps: 4 })
  await page.mouse.up()
  await expect(page.getByRole("dialog")).toHaveCount(0)
})

test("the list has every building once", async ({ page }) => {
  await page.goto("")
  await buildingsButton(page).click()
  const names = THING_TYPES.map(catalogEntry).flatMap(({ kind, name }) => (kind === "building" ? [name] : []))
  await expect(list(page).getByRole("button")).toHaveText([...names, "Close"])
  await page.screenshot({ path: "test-results/buildings.png" })
})

test("the list works with the keyboard alone, and its keys don't reach the island", async ({ page }) => {
  await stopTime(page)
  await page.goto("")
  const before = await island(page)
  await page.keyboard.press("Tab")
  await expect(buildingsButton(page)).toBeFocused()
  await page.keyboard.press("Enter")
  await expect(list(page)).toBeVisible()
  for (const key of ["ArrowLeft", "ArrowUp"]) await page.keyboard.press(key)
  await page.keyboard.press("Escape")
  await expect(list(page)).toBeHidden()
  await expect(buildingsButton(page)).toBeFocused()
  await page.keyboard.press("Tab") // off the button, whose frame would show
  expect((await island(page)).equals(before)).toBe(true)

  await buildingsButton(page).press("Enter")
  await expect(list(page).getByRole("button").first()).toBeFocused()
  await page.keyboard.press("Tab")
  await page.keyboard.press("Enter")
  const second = catalogEntry(THING_TYPES[1]!).name
  await arrivedIn(page, second)
  await page.keyboard.press("Escape")
  await expect(room(page, second)).toBeHidden()
})

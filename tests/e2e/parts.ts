import type { Locator, Page } from "@playwright/test"
import { type SavedObject, writeSave } from "../../src/sim/save"
import { expect } from "./fixtures"

// What several test files use: parts of the page, and ways to set up or look at the island.

export const menuItem = (page: Page, name: string) =>
  page.getByRole("navigation", { name: "Build" }).getByRole("button", { name })
export const selected = (page: Page) => page.getByRole("region", { name: "Selected" })

/** Puts an island in the browser before the game starts, each time the page loads. */
export const storeIsland = (page: Page, objects: SavedObject[]) =>
  page.addInitScript((text) => (localStorage["penguin-town:island"] = text), writeSave(objects))

/** What stands on the island, as the browser keeps it. */
export const keptObjects = (page: Page): Promise<SavedObject[]> =>
  page.evaluate(() => JSON.parse(localStorage["penguin-town:island"]).objects)

export const room = (page: Page, name: string) => page.getByRole("dialog", { name, exact: true })

/** Waits until a room is on show. Its name only appears once it has arrived, unless the player came from the island. */
export async function arrivedIn(page: Page, name: string) {
  await expect(room(page, name)).toBeVisible()
  await expect(room(page, name).getByRole("status")).toBeHidden()
}

/** The smallest a button may be for a finger: 44 pixels, but positions on the page aren't exact. */
export const FINGER = 43.9

/**
 * Takes pictures until two in a row are equal, and returns the last. Pass the picture from before
 * a change to also wait for that change to show, because a slow machine draws it late.
 */
export async function settledPicture(take: () => Promise<Buffer>, before?: Buffer): Promise<Buffer> {
  let picture = await take()
  await expect
    .poll(async () => {
      const previous = picture
      picture = await take()
      return picture.equals(previous) && !(before && picture.equals(before))
    })
    .toBe(true)
  return picture
}

/** Checks that every button of a dialog is on the page without scrolling, and large enough for a finger. */
export async function expectInReach(dialog: Locator, width: number, height: number) {
  expect(await dialog.evaluate((element) => element.scrollHeight - element.clientHeight)).toBe(0)
  for (const button of await dialog.getByRole("button").all()) {
    const { x, y, width: wide, height: high } = (await button.boundingBox())!
    expect(Math.min(wide, high)).toBeGreaterThanOrEqual(FINGER)
    expect(Math.min(x, y)).toBeGreaterThanOrEqual(0)
    expect(x + wide).toBeLessThanOrEqual(width)
    expect(y + high).toBeLessThanOrEqual(height)
  }
}

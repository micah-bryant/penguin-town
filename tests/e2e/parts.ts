import type { Locator, Page } from "@playwright/test"
import { type SavedObject, writeSave } from "../../src/sim/save"
import { expect } from "./fixtures"

// What several test files use: parts of the page, and ways to set up or look at the island.

export const menuItem = (page: Page, name: string) =>
  page.getByRole("navigation", { name: "Build" }).getByRole("button", { name })
export const selected = (page: Page) => page.getByRole("region", { name: "Selected" })

/** Puts an island in the browser before the game starts, each time the page loads. */
export const storeIsland = (page: Page, objects: SavedObject[]) =>
  page.addInitScript((text) => {
    // Init scripts run in every frame, and A Dark Room's sandbox refuses localStorage.
    if (window === window.top) localStorage["penguin-town:island"] = text
  }, writeSave(objects))

/** What stands on the island, as the browser keeps it. */
export const keptObjects = (page: Page): Promise<SavedObject[]> =>
  page.evaluate(() => JSON.parse(localStorage["penguin-town:island"]).objects)

export const room = (page: Page, name: string) => page.getByRole("dialog", { name, exact: true })

/** The colors of the two players of a table game, as the browser gives them. */
export const STAR_COLOR = "rgb(255, 133, 82)"
export const MOON_COLOR = "rgb(125, 95, 208)"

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

/**
 * Checks that every button of a dialog is in view without scrolling, large enough for a finger, and has nothing over
 * its middle. Looks at all of them in one go, because asking about each square of a board takes minutes on a slow machine.
 */
export async function expectInReach(dialog: Locator, width: number, height: number) {
  expect(await dialog.evaluate((element) => element.scrollHeight - element.clientHeight)).toBe(0)
  const outOfReach = await dialog.getByRole("button").evaluateAll(
    (buttons, screen) =>
      buttons
        .filter((button) => {
          const { left, top, right, bottom, width: wide, height: high } = button.getBoundingClientRect()
          const isLargeEnough = Math.min(wide, high) >= screen.finger
          const isInView = Math.min(left, top) >= 0 && right <= screen.width && bottom <= screen.height
          const isOnTop = button.contains(document.elementFromPoint(left + wide / 2, top + high / 2))
          return !(isLargeEnough && isInView && isOnTop)
        })
        .map((button) => button.ariaLabel ?? button.textContent),
    { width, height, finger: FINGER },
  )
  expect(outOfReach).toEqual([])
}

import type { Page } from "@playwright/test"
import { expect } from "./fixtures"

// What several test files use: parts of the page, and ways to set up or look at the island.

export const hud = (page: Page) => page.getByRole("region", { name: "Island" })
export const menuItem = (page: Page, name: string) =>
  page.getByRole("navigation", { name: "Build" }).getByRole("button", { name })
export const selected = (page: Page) => page.getByRole("region", { name: "Selected" })

/** Puts a save in the browser before the game starts, each time the page loads. */
export const storeIsland = (page: Page, save: string) =>
  page.addInitScript((text) => (localStorage["penguin-tycoon:island"] = text), save)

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

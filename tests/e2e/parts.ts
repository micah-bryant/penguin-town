import type { Page } from "@playwright/test"

/** Where things are on the page, for tests that use the same ones. */
export const hud = (page: Page) => page.getByRole("region", { name: "Island" })
export const menuItem = (page: Page, name: string) =>
  page.getByRole("navigation", { name: "Build" }).getByRole("button", { name })
export const selected = (page: Page) => page.getByRole("region", { name: "Selected" })

/** Puts a save in the browser before the game starts, each time the page loads. */
export const storeIsland = (page: Page, save: string) =>
  page.addInitScript((text) => (localStorage["penguin-tycoon:island"] = text), save)

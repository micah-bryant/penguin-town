import { expect, type Page, test as base } from "@playwright/test"

/** The page counts as loaded before the models have arrived, so this waits for the game itself. */
export async function waitForGame(page: Page) {
  await page.getByText("Building the island").waitFor({ state: "hidden" })
  await expect(page.locator("#status")).toBeHidden() // still showing means it couldn't start
}

/**
 * Playwright's test, except that opening or reloading the page waits for the game to start,
 * and any error in the browser fails the test.
 */
export const test = base.extend({
  page: async ({ page }, use) => {
    const problems: string[] = []
    page.on("pageerror", (error) => problems.push(String(error)))
    page.on("console", (message) => {
      if (message.type() === "error") problems.push(message.text())
    })
    const { goto, reload } = page
    page.goto = async (...args) => {
      const response = await goto.apply(page, args)
      await waitForGame(page)
      return response
    }
    page.reload = async (...args) => {
      const response = await reload.apply(page, args)
      await waitForGame(page)
      return response
    }
    await use(page)
    expect(problems).toEqual([])
  },
})

export { expect }

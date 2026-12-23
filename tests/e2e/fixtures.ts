import { expect, type Page, test as base } from "@playwright/test"

const IS_LIVE = Boolean(process.env.BASE_URL)
/** What a server answers that can't send a file right now. */
const BUSY = 503

/** The page counts as loaded before the models have arrived, so this waits for the game itself. */
export async function waitForGame(page: Page) {
  await page.getByText("Getting the island ready").waitFor({ state: "hidden" })
  await expect(page.locator("#status")).toBeHidden() // still showing means it couldn't start
  // Only the first picture turns the camera to where the view starts, and a test can press before that.
  await page.evaluate(() => new Promise(requestAnimationFrame))
}

/**
 * The address, with Christmas off unless it says otherwise, so that the tests are the same all year. Christmas has
 * tests of its own.
 */
function outOfSeason(url: string) {
  const [path, hash] = url.split("#")
  if (path!.includes("christmas=")) return url
  return `${path}${path!.includes("?") ? "&" : "?"}christmas=off${hash === undefined ? "" : `#${hash}`}`
}

/**
 * Playwright's test, except that opening the page turns Christmas off unless the address says otherwise, opening or
 * reloading it waits for the game to start, and any error in the browser fails the test. Right after a release, the live
 * site now and then refuses a file for a moment, which is no error if the game asks again and gets it.
 */
export const test = base.extend({
  page: async ({ page }, use) => {
    const problems: string[] = []
    page.on("pageerror", (error) => problems.push(String(error)))
    /** The files that were refused and haven't come since. */
    const missing = new Set<string>()
    page.on("response", (response) => {
      if (response.status() === BUSY) missing.add(response.url())
      else missing.delete(response.url())
    })
    page.on("console", (message) => {
      const isRefusal = IS_LIVE && message.text().includes(`status of ${BUSY}`)
      if (message.type() === "error" && !isRefusal) problems.push(message.text())
    })
    const { goto, reload } = page
    page.goto = async (url, ...rest) => {
      const response = await goto.call(page, outOfSeason(url), ...rest)
      await waitForGame(page)
      return response
    }
    page.reload = async (...args) => {
      const response = await reload.apply(page, args)
      await waitForGame(page)
      return response
    }
    await use(page)
    expect([...problems, ...missing]).toEqual([])
  },
})

export { expect }

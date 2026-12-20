import { expect, test as base } from "@playwright/test"

/** A page that fails the test if the browser reports any error. */
export const test = base.extend({
  page: async ({ page }, use) => {
    const problems: string[] = []
    page.on("pageerror", (error) => problems.push(String(error)))
    page.on("console", (message) => {
      if (message.type() === "error") problems.push(message.text())
    })
    // The page counts as loaded before the models have arrived.
    const ready = () => page.getByText("Building the island").waitFor({ state: "hidden" })
    const { goto, reload } = page
    page.goto = async (...args) => {
      const response = await goto.apply(page, args)
      await ready()
      return response
    }
    page.reload = async (...args) => {
      const response = await reload.apply(page, args)
      await ready()
      return response
    }
    await use(page)
    expect(problems).toEqual([])
  },
})

export { expect }

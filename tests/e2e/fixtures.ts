import { expect, test as base } from "@playwright/test"

/** A page that fails the test if the browser reports any error. */
export const test = base.extend({
  page: async ({ page }, use) => {
    const problems: string[] = []
    page.on("pageerror", (error) => problems.push(String(error)))
    page.on("console", (message) => {
      if (message.type() === "error") problems.push(message.text())
    })
    await use(page)
    expect(problems).toEqual([])
  },
})

export { expect }

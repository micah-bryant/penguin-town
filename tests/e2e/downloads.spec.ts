import type { Page } from "@playwright/test"
import { expect, test } from "./fixtures"
import { arrivedIn, goInside } from "./parts"
import { goToFrontOf, standing } from "./tiles"

/** The addresses of the models that are asked for over the network from now on. */
function requested(page: Page) {
  const addresses: string[] = []
  page.on("request", (request) => {
    if (request.url().endsWith(".glb")) addresses.push(request.url())
  })
  return addresses
}

/** Waits until all of these are kept in the browser's storage, which takes a moment longer than fetching them. */
const kept = (page: Page, addresses: string[]) =>
  expect
    .poll(async () => {
      const requests = await page.evaluate(async () =>
        (await (await caches.open("penguin-town-models")).keys()).map(({ url }) => url),
      )
      return addresses.filter((address) => !requests.includes(address))
    })
    .toEqual([])

test("what is behind the doors of a room is already there when the player goes on", async ({ page }) => {
  await page.goto("")
  const models = requested(page)
  await goInside(page, "Coffee Shop")
  await arrivedIn(page, "Coffee Shop")
  await expect.poll(() => models.some((address) => address.includes("/bookRoom-"))).toBe(true)
  await kept(page, models)
  models.length = 0
  await page.getByRole("button", { name: "Go upstairs" }).click()
  await arrivedIn(page, "Book Room")
  expect(models).toEqual([])
})

test("a building that the player zooms in on is fetched before it is opened", async ({ page }) => {
  await page.goto("")
  const models = requested(page)
  await goToFrontOf(page, standing("coffeeShop"), 0, 0)
  await expect.poll(() => models.some((address) => address.includes("/coffeeShop-"))).toBe(true)
})

test("on the next visit nothing is downloaded again, and models of earlier releases are gone", async ({ page }) => {
  const models = requested(page)
  await page.goto("")
  await goInside(page, "Igloo")
  await arrivedIn(page, "Igloo")
  await kept(page, models)
  await page.evaluate(async () =>
    (await caches.open("penguin-town-models")).put("assets/old-12345678.glb", new Response("")),
  )
  models.length = 0
  await page.reload()
  await goInside(page, "Igloo")
  await arrivedIn(page, "Igloo")
  expect(models).toEqual([])
  const old = () =>
    page.evaluate(async () => (await caches.open("penguin-town-models")).match("assets/old-12345678.glb"))
  await expect.poll(async () => (await old()) === undefined).toBe(true)
})

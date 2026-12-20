import type { Page } from "@playwright/test"
import { catalogEntry, type ObjectType } from "../../src/sim/catalog"
import { expect, test, waitForGame } from "./fixtures"
import { hud, selected, settledPicture, storeIsland } from "./parts"
import { onScreen } from "./tiles"

const village = (type: ObjectType) =>
  JSON.stringify({ version: 2, coins: 0, objects: [{ type, x: 14, z: 14, rotation: 0, level: 1 }] })

const room = (page: Page, name: string) => page.getByRole("dialog", { name })
/** The middle of the room, without the panel. */
const picture = (page: Page) => page.screenshot({ clip: { x: 340, y: 120, width: 600, height: 560 } })

async function select(page: Page, type: ObjectType) {
  const { width, depth } = catalogEntry(type)
  await page.mouse.click(...onScreen(page, 14 + (width - 1) / 2, 14 + (depth - 1) / 2, 0.4))
  await expect(selected(page)).toContainText(catalogEntry(type).name)
}

test("penguins order inside the Pizza Parlor, and the island goes on earning meanwhile", async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "no-preference" })
  await page.clock.install()
  await storeIsland(page, village("pizzaParlor"))
  await page.goto("")
  await select(page, "pizzaParlor")
  await selected(page).getByRole("button", { name: "Go inside" }).click()

  const inside = room(page, "Pizza Parlor")
  await expect(inside.getByRole("img", { name: "Penguins inside the Pizza Parlor" })).toBeVisible()
  await expect(inside.locator(".bubble:visible", { hasText: "🍕" }).first()).toBeVisible({ timeout: 60_000 })
  await page.screenshot({ path: "test-results/inside-pizza.png" })
  const before = await picture(page)
  await expect.poll(async () => (await picture(page)).equals(before)).toBe(false)

  await page.clock.fastForward(600_000)
  await inside.getByRole("button", { name: "Back to the island" }).click()
  await expect(inside).toBeHidden()
  await expect(hud(page)).toContainText(/\b[5-9]\d\d coins/)
})

test("with less motion, rooms are a still picture that can be looked around in", async ({ page }) => {
  await storeIsland(page, village("theater"))
  await page.goto("")
  await select(page, "theater")
  await selected(page).getByRole("button", { name: "Go inside" }).click()
  await expect(room(page, "Theater").getByRole("status")).toBeHidden()
  const before = await settledPicture(() => picture(page))
  await page.mouse.move(640, 400)
  await page.mouse.wheel(0, -600)
  await settledPicture(() => picture(page), before)
})

test("keys pressed inside don't reach the island, and Escape leaves", async ({ page }) => {
  await storeIsland(page, village("igloo"))
  await page.goto("")
  await select(page, "igloo")
  const island = await settledPicture(() => picture(page))
  await selected(page).getByRole("button", { name: "Go inside" }).click()
  await expect(room(page, "Igloo").getByRole("status")).toBeHidden()
  for (const key of ["ArrowLeft", "ArrowUp", "r"]) await page.keyboard.press(key)
  await page.keyboard.press("Escape")
  await expect(room(page, "Igloo")).toBeHidden()
  await expect(selected(page)).toContainText("Igloo") // the same Escape didn't also deselect it
  await expect.poll(async () => (await picture(page)).equals(island)).toBe(true)
})

test("each building shows its own room", async ({ page }) => {
  const objects = [
    { type: "igloo", x: 14, z: 14, rotation: 0, level: 1 },
    { type: "theater", x: 18, z: 14, rotation: 0, level: 1 },
  ]
  await storeIsland(page, JSON.stringify({ version: 2, coins: 0, objects }))
  await page.goto("")
  await select(page, "igloo")
  const enter = selected(page).getByRole("button", { name: "Go inside" })
  await enter.click()
  await expect(room(page, "Igloo").getByRole("status")).toBeHidden()
  const igloo = await settledPicture(() => picture(page))
  await page.keyboard.press("Escape")

  await page.mouse.click(...onScreen(page, 19.5, 15, 0.4))
  await expect(selected(page)).toContainText("Theater")
  await enter.click()
  await expect(room(page, "Theater").getByRole("status")).toBeHidden()
  await settledPicture(() => picture(page), igloo)
})

test("a room that doesn't download says so, and opens on the next try", async ({ context }) => {
  const page = await context.newPage() // not the usual page, which fails on any error
  await storeIsland(page, village("igloo"))
  await page.goto("")
  await waitForGame(page)
  await page.route("**/igloo*.glb", (route) => route.abort()) // the outside has arrived by now
  await select(page, "igloo")
  const enter = selected(page).getByRole("button", { name: "Go inside" })
  await enter.click()
  await expect(room(page, "Igloo").getByRole("status")).toHaveText(/The door is stuck/)
  await page.unroute("**/igloo*.glb")
  await page.keyboard.press("Escape")
  await enter.click()
  await expect(room(page, "Igloo").getByRole("status")).toBeHidden()
})

async function goInside(page: Page, type: ObjectType) {
  const { name, width, depth } = catalogEntry(type)
  const [x, z] = type === "lighthouse" ? [3, 16] : [14, 14] // the Lighthouse has to be near the sea
  await storeIsland(page, JSON.stringify({ version: 2, coins: 0, objects: [{ type, x, z, rotation: 0, level: 1 }] }))
  await page.goto("")
  await page.mouse.click(...onScreen(page, x + (width - 1) / 2, z + (depth - 1) / 2, 0.4))
  await selected(page).getByRole("button", { name: "Go inside" }).click()
  await expect(room(page, name).getByRole("status")).toBeHidden()
}

for (const [type, enter, beyond, back] of [
  ["lighthouse", "Climb to the beacon", "Beacon", "Go back down"],
  ["coffeeShop", "Go upstairs", "Book Room", "Go downstairs"],
  ["skiLodge", "Climb to the attic", "Attic", "Go back down"],
  ["phoneOffice", "A loose panel?", "Command Room", "Back to the phones"],
  ["nightClub", "Go upstairs", "Dance Lounge", "Go downstairs"],
  ["nightClub", "A hollow speaker?", "Boiler Room", "Climb back up"],
  ["hotel", "Lift to the spa", "Spa", "Back to the lobby"],
  ["hotel", "Lift to the roof", "Rooftop", "Back to the lobby"],
  ["mineShack", "Into the cave", "Underground Pool", "To the mine"],
] as const) {
  test(`the ${beyond} is reached from inside, and leads back`, async ({ page }) => {
    const { name } = catalogEntry(type)
    await goInside(page, type)
    const before = await settledPicture(() => picture(page))
    await page.screenshot({ path: `test-results/door-${type}.png` })

    await room(page, name).getByRole("button", { name: enter }).click()
    await expect(room(page, beyond).getByRole("status")).toBeHidden()
    await settledPicture(() => picture(page), before)
    await page.screenshot({ path: `test-results/beyond-${beyond.replaceAll(" ", "")}.png` })

    await expect(room(page, beyond).getByRole("button", { name: back })).toBeFocused()
    await page.keyboard.press("Enter")
    await expect(room(page, name).getByRole("button", { name: enter })).toBeVisible()
    await page.keyboard.press("Escape")
    await expect(room(page, name)).toBeHidden()
    await expect(selected(page)).toContainText(name)
  })
}

test("the mine and the Night Club are joined underground", async ({ page }) => {
  await goInside(page, "mineShack")
  await page.getByRole("button", { name: "Into the cave" }).click()
  await page.getByRole("button", { name: "To the boiler room" }).click()
  await page.getByRole("button", { name: "Climb back up" }).click()
  await expect(room(page, "Night Club").getByRole("button", { name: "A hollow speaker?" })).toBeVisible()
  await page.getByRole("button", { name: "Back to the island" }).click()
  await expect(selected(page)).toContainText("Mine Shack") // where the player went in
})

test("the room on show stays when the next one doesn't download", async ({ context }) => {
  const page = await context.newPage() // not the usual page, which fails on any error
  await storeIsland(page, village("coffeeShop"))
  await page.goto("")
  await waitForGame(page)
  await page.route("**/bookRoom*.glb", (route) => route.abort())
  await select(page, "coffeeShop")
  await selected(page).getByRole("button", { name: "Go inside" }).click()
  const upstairs = page.getByRole("button", { name: "Go upstairs" })
  await upstairs.click()
  await expect(room(page, "Coffee Shop").getByRole("status")).toHaveText(/The door is stuck/)
  await page.unroute("**/bookRoom*.glb")
  await upstairs.click()
  await expect(room(page, "Book Room").getByRole("status")).toBeHidden()
})

for (const type of ["pineTree", "petPark"] as const) {
  test(`the ${catalogEntry(type).name} can't be entered or upgraded`, async ({ page }) => {
    await storeIsland(page, village(type))
    await page.goto("")
    await select(page, type)
    await expect(selected(page).getByRole("button", { name: "Go inside" })).toBeHidden()
    await expect(selected(page).getByRole("button", { name: /Upgrade/ })).toBeHidden()
  })
}

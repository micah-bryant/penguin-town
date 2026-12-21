import type { Locator, Page } from "@playwright/test"
import { catalogEntry, type ObjectType } from "../../src/sim/catalog"
import type { SavedObject } from "../../src/sim/save"
import { expect, test, waitForGame } from "./fixtures"
import { arrivedIn, room, selected, settledPicture, storeIsland } from "./parts"
import { onScreen } from "./tiles"

/** An island with one thing on it. The Lighthouse has to be near the sea. */
const village = (type: ObjectType): [SavedObject] => [
  { type, ...(type === "lighthouse" ? { x: 3, z: 21 } : { x: 21, z: 21 }), rotation: 0 },
]
/** The middle of the room, without the panel. */
const picture = (page: Page) => page.screenshot({ clip: { x: 340, y: 120, width: 600, height: 560 } })

async function select(page: Page, { type, x, z }: SavedObject) {
  const { name, width, depth } = catalogEntry(type)
  await page.mouse.click(...onScreen(page, x + (width - 1) / 2, z + (depth - 1) / 2, 0.4))
  await expect(selected(page)).toContainText(name)
}

const enter = (page: Page) => selected(page).getByRole("button", { name: "Go inside" })

/** Starts on an island with only this building, and goes in. */
async function goInside(page: Page, type: ObjectType) {
  const [building] = village(type)
  await storeIsland(page, [building])
  await page.goto("")
  await waitForGame(page)
  await select(page, building)
  await enter(page).click()
  await arrivedIn(page, catalogEntry(type).name)
}

test("penguins order inside the Pizza Parlor", async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "no-preference" })
  await goInside(page, "pizzaParlor")

  const inside = room(page, "Pizza Parlor")
  await expect(inside.getByRole("img", { name: "Penguins inside the Pizza Parlor" })).toBeVisible()
  await expect(inside.locator(".bubble:visible", { hasText: "🍕" }).first()).toBeVisible({ timeout: 60_000 })
  await page.screenshot({ path: "test-results/inside-pizza.png" })
  const before = await picture(page)
  await expect.poll(async () => (await picture(page)).equals(before)).toBe(false)

  await inside.getByRole("button", { name: "Back to the island" }).click()
  await expect(inside).toBeHidden()
})

test("with less motion, rooms are a still picture that can be looked around in", async ({ page }) => {
  await goInside(page, "theater")
  const before = await settledPicture(() => picture(page))
  await page.mouse.move(640, 400)
  await page.mouse.wheel(0, -600)
  await settledPicture(() => picture(page), before)
})

test("keys pressed inside don't reach the island, and Escape leaves", async ({ page }) => {
  const [igloo] = village("igloo")
  await storeIsland(page, [igloo])
  await page.goto("")
  await select(page, igloo)
  const island = await settledPicture(() => picture(page))
  await enter(page).click()
  await arrivedIn(page, "Igloo")
  for (const key of ["ArrowLeft", "ArrowUp", "r"]) await page.keyboard.press(key)
  await page.keyboard.press("Escape")
  await expect(room(page, "Igloo")).toBeHidden()
  await expect(selected(page)).toContainText("Igloo") // the same Escape didn't also deselect it
  await expect.poll(async () => (await picture(page)).equals(island)).toBe(true)
})

test("each building shows its own room", async ({ page }) => {
  const [igloo] = village("igloo")
  const theater = { type: "theater", x: 25, z: 21, rotation: 0 } as const
  await storeIsland(page, [igloo, theater])
  await page.goto("")
  await select(page, igloo)
  await enter(page).click()
  await arrivedIn(page, "Igloo")
  const before = await settledPicture(() => picture(page))
  await page.keyboard.press("Escape")

  await select(page, theater)
  await enter(page).click()
  await arrivedIn(page, "Theater")
  await settledPicture(() => picture(page), before)
})

test("a room frees its drawing buffer once left, and has it back on the way in", async ({ page }) => {
  await goInside(page, "igloo")
  /** How many dots wide the drawing is, and how many the canvas shows. */
  const widths = () =>
    page
      .locator("dialog.room canvas")
      .evaluate(
        (canvas: HTMLCanvasElement) => [canvas.width, Math.floor(canvas.clientWidth * devicePixelRatio)] as const,
      )
  const isFull = async () => {
    const [drawn, shown] = await widths()
    return drawn === shown && drawn > 0
  }
  await expect.poll(isFull).toBe(true)
  await page.keyboard.press("Escape")
  await expect.poll(async () => (await widths())[0]).toBeLessThan(3) // one dot, times a pixel ratio of up to 2
  await enter(page).click()
  await arrivedIn(page, "Igloo")
  await expect.poll(isFull).toBe(true)
})

test("doors move with the room when the page changes size", async ({ page }) => {
  await goInside(page, "coffeeShop")
  const stairs = page.getByRole("button", { name: "Go upstairs" })
  await expect.poll(async () => (await stairs.boundingBox())?.width).toBeGreaterThan(60) // placed on the stairs
  const before = (await stairs.boundingBox())!
  await page.setViewportSize({ width: 900, height: 720 })
  await expect.poll(async () => (await stairs.boundingBox())!.x).not.toBe(before.x)
})

test("a room that doesn't download says so, and opens on the next try", async ({ context }) => {
  const page = await context.newPage() // not the usual page, which fails on any error
  const [igloo] = village("igloo")
  await storeIsland(page, [igloo])
  await page.goto("")
  await waitForGame(page)
  await page.route("**/igloo*.glb", (route) => route.abort()) // the outside has arrived by now
  await select(page, igloo)
  await enter(page).click()
  await expect(room(page, "Igloo").getByRole("status")).toHaveText(/The door is stuck/)
  await page.unroute("**/igloo*.glb")
  await page.keyboard.press("Escape")
  await enter(page).click()
  await arrivedIn(page, "Igloo")
})

for (const [type, way, beyond, back] of [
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

    await room(page, name).getByRole("button", { name: way }).click()
    await arrivedIn(page, beyond)
    await settledPicture(() => picture(page), before)
    await page.screenshot({ path: `test-results/beyond-${beyond.replaceAll(" ", "")}.png` })

    await expect(room(page, beyond).getByRole("button", { name: back })).toBeFocused()
    await page.keyboard.press("Enter")
    await expect(room(page, name).getByRole("button", { name: way })).toBeVisible()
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
  await page.route("**/bookRoom*.glb", (route) => route.abort())
  await goInside(page, "coffeeShop")
  const upstairs = page.getByRole("button", { name: "Go upstairs" })
  await upstairs.click()
  await expect(room(page, "Coffee Shop").getByRole("status")).toHaveText(/The door is stuck/)
  await page.unroute("**/bookRoom*.glb")
  await upstairs.click()
  await arrivedIn(page, "Book Room")
})

test("the stairs themselves lead upstairs, and show where they go when pointed at", async ({ page }) => {
  await goInside(page, "coffeeShop")
  const stairs = page.getByRole("button", { name: "Go upstairs" })
  const name = stairs.getByText("Go upstairs")
  // About as large as the stairs, once the first picture has placed it.
  await expect
    .poll(async () => Math.min((await stairs.boundingBox())!.width, (await stairs.boundingBox())!.height))
    .toBeGreaterThan(60)
  await expect(name).toHaveCSS("opacity", "0") // nothing covers the room
  await stairs.hover()
  await expect(name).toHaveCSS("opacity", "1")
  await stairs.click()
  await arrivedIn(page, "Book Room")
})

test("games open from their buttons in the panel, and from the tables and machines themselves", async ({ page }) => {
  await goInside(page, "skiLodge")
  await expect(page.locator(".door")).toHaveCount(5) // the ladder, the fishing door and three tables
  // One button for each game for screen readers and keys: the one in the panel.
  await expect(page.getByRole("button", { name: /^Play/ })).toHaveCount(2)
  await expect(page.getByRole("button", { name: "Play Frosty Four" })).toBeVisible()
  await expect(page.getByRole("button", { name: "Play Fishing Hole" })).toBeVisible()
  // Placed on the table or machine by the first picture, rather than hidden.
  const onItem = (game: string) => page.locator('.door[style*="translate"]:not([hidden])', { hasText: `Play ${game}` })
  await expect(onItem("Frosty Four")).not.toHaveCount(0)
  await onItem("Fishing Hole").click()
  await expect(room(page, "Fishing Hole")).toBeVisible()
  await room(page, "Fishing Hole").getByRole("button", { name: "Close" }).click()
  await page.getByRole("button", { name: "Play Frosty Four" }).click()
  await expect(room(page, "Frosty Four")).toBeVisible()
  await room(page, "Frosty Four").getByRole("button", { name: "Close" }).click()
  await page.getByRole("button", { name: "Climb to the attic" }).click()
  await expect(page.getByRole("heading", { name: /attic/i })).toBeVisible()
  await expect(page.getByRole("button", { name: "Play Fishing Hole" })).toHaveCount(0) // the lodge's are gone
})

test("doors show their names only when pointed at, and when out of view become markers in reach", async ({ page }) => {
  await goInside(page, "hotel")
  const lifts = ["Lift to the spa", "Lift to the roof"].map((name) => page.getByRole("button", { name }))
  const [spa] = lifts as [Locator, Locator]
  await expect(spa).toHaveAttribute("style", /width/) // on its doorway, as big as it looks
  await expect(spa.locator("span")).toHaveCSS("opacity", "0")
  await spa.hover()
  await expect(spa.locator("span")).toHaveCSS("opacity", "1")
  await page.mouse.move(640, 400)
  await page.mouse.wheel(0, -5000) // as close as it goes
  for (const [key, times] of [
    ["ArrowRight", 12],
    ["ArrowUp", 24],
  ] as const)
    for (let i = 0; i < times; i++) await page.keyboard.press(key)
  for (const lift of lifts) {
    await expect(lift).toHaveClass(/off-doorway/) // out of view
    await expect(lift.locator("span")).toHaveCSS("opacity", "0")
  }
  for (const lift of lifts) await lift.click({ trial: true }) // fails if something covers it
  await spa.hover()
  await expect(spa.locator("span")).toHaveCSS("opacity", "1")
  await page.screenshot({ path: "test-results/inside-doors.png" })
})

for (const type of ["pineTree", "petPark"] as const) {
  test(`the ${catalogEntry(type).name} can't be entered`, async ({ page }) => {
    const [sight] = village(type)
    await storeIsland(page, [sight])
    await page.goto("")
    await select(page, sight)
    await expect(enter(page)).toBeHidden()
  })
}

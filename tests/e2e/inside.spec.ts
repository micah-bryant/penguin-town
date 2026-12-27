import type { Locator, Page } from "@playwright/test"
import { expect, test, waitForGame } from "./fixtures"
import { arrivedIn, goInside, room, settledPicture, stopTime } from "./parts"

/** The middle of the room, without the panel. */
const picture = (page: Page) => page.screenshot({ clip: { x: 340, y: 120, width: 600, height: 560 } })
/** Behind the room, at the top right, where a room indoors leaves the plain sky. */
const sky = (page: Page) => page.screenshot({ clip: { x: 1270, y: 4, width: 6, height: 6 } })

/** Starts the game, goes into a building and waits for its room. */
async function visit(page: Page, building: string) {
  await page.goto("?christmas=off")
  await waitForGame(page)
  await goInside(page, building)
  await arrivedIn(page, building)
}

test("penguins order inside the Pizza Parlor", async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "no-preference" })
  // Numbers spread evenly, and the same every time.
  await page.addInitScript(() => {
    let draws = 0
    Math.random = () => (++draws * 0.618034) % 1
  })
  await visit(page, "Pizza Parlor")

  const inside = room(page, "Pizza Parlor")
  await expect(inside.getByRole("img", { name: "Penguins inside the Pizza Parlor" })).toBeVisible()
  await expect(inside.locator(".bubble:visible", { hasText: "🍕" }).first()).toBeVisible()
  await page.screenshot({ path: "test-results/inside-pizza.png" })
  const before = await picture(page)
  await expect.poll(async () => (await picture(page)).equals(before)).toBe(false)

  await inside.getByRole("button", { name: "Back to the island" }).click()
  await expect(inside).toBeHidden()
})

test("the front door leads back outside, and upstairs the way out is through the room below", async ({ page }) => {
  await visit(page, "Coffee Shop")
  const frontDoor = page.getByRole("button", { name: "Go outside" })
  await page.getByRole("button", { name: "Go upstairs" }).click()
  await arrivedIn(page, "Book Room")
  await expect(frontDoor).toHaveCount(0)
  await page.getByRole("button", { name: "Go downstairs" }).click()
  await arrivedIn(page, "Coffee Shop")
  await expect(frontDoor).toHaveAttribute("style", /width/) // on the doorway itself, not a marker beside it
  await frontDoor.click()
  await expect(room(page, "Coffee Shop")).toBeHidden()
  await goInside(page, "Igloo") // from the island
  await arrivedIn(page, "Igloo")
})

test("with less motion, rooms are a still picture that can be looked around in", async ({ page }) => {
  await visit(page, "Theater")
  const before = await settledPicture(() => picture(page))
  await page.mouse.move(640, 400)
  await page.mouse.wheel(0, -600)
  await settledPicture(() => picture(page), before)
})

test("with less motion, even those who swim in the Underground Pool are still", async ({ page }) => {
  await visit(page, "Mine Shack")
  await page.getByRole("button", { name: "Into the cave" }).click()
  await arrivedIn(page, "Underground Pool")
  const still = await settledPicture(() => picture(page))
  // Many more, as two in a row can be of the same moment on a slow machine.
  for (let i = 0; i < 10; i++) expect((await picture(page)).equals(still)).toBe(true)
})

test("keys pressed inside don't reach the island, which is as it was after Escape leaves", async ({ page }) => {
  await stopTime(page)
  await page.goto("")
  const start = await settledPicture(() => picture(page))
  await page.mouse.move(640, 400)
  await page.mouse.wheel(0, -600) // so that a view gone back to the start would be noticed
  const island = await settledPicture(() => picture(page), start)
  await goInside(page, "Igloo")
  await arrivedIn(page, "Igloo")
  for (const key of ["ArrowLeft", "ArrowUp"]) await page.keyboard.press(key)
  await page.keyboard.press("Escape")
  await expect(room(page, "Igloo")).toBeHidden()
  await expect.poll(async () => (await picture(page)).equals(island)).toBe(true)
  await page.mouse.wheel(0, 300)
  await settledPicture(() => picture(page), island) // it is being drawn again, not only still there
})

test("each building shows its own room", async ({ page }) => {
  await visit(page, "Igloo")
  const before = await settledPicture(() => picture(page))
  await page.keyboard.press("Escape")

  await goInside(page, "Theater")
  await arrivedIn(page, "Theater")
  await settledPicture(() => picture(page), before)
})

test("a room frees its drawing buffer once left, and has it back on the way in", async ({ page }) => {
  await visit(page, "Igloo")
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
  await goInside(page, "Igloo")
  await arrivedIn(page, "Igloo")
  await expect.poll(isFull).toBe(true)
})

test("the Pirate Ship opens from the island, on a wide screen and on a phone", async ({ page }) => {
  await visit(page, "Pirate Ship")
  await page.screenshot({ path: "test-results/inside-ship.png" })
  const wide = await settledPicture(() => picture(page))
  await page.setViewportSize({ width: 390, height: 844 })
  await expect.poll(async () => (await page.screenshot()).equals(wide)).toBe(false)
  await expect(room(page, "Pirate Ship").getByRole("img", { name: "Penguins inside the Pirate Ship" })).toBeVisible()
  await page.screenshot({ path: "test-results/inside-ship-phone.png" })
  await page.keyboard.press("Escape")
  await expect(room(page, "Pirate Ship")).toBeHidden()
})

test("doors move with the room when the page changes size", async ({ page }) => {
  await visit(page, "Coffee Shop")
  const stairs = page.getByRole("button", { name: "Go upstairs" })
  await expect.poll(async () => (await stairs.boundingBox())?.width).toBeGreaterThan(60) // placed on the stairs
  const before = (await stairs.boundingBox())!
  await page.setViewportSize({ width: 900, height: 720 })
  await expect.poll(async () => (await stairs.boundingBox())!.x).not.toBe(before.x)
})

test("a room that doesn't download says so, and opens on the next try", async ({ context }) => {
  const page = await context.newPage() // not the usual page, which fails on any error
  await page.goto("?christmas=off")
  await waitForGame(page)
  await page.route("**/igloo*.glb", (route) => route.abort()) // the outside has arrived by now
  await goInside(page, "Igloo")
  await expect(room(page, "Igloo").getByRole("status")).toHaveText(/The door is stuck/)
  await page.unroute("**/igloo*.glb")
  await page.keyboard.press("Escape")
  await goInside(page, "Igloo")
  await arrivedIn(page, "Igloo")
})

for (const [name, way, beyond, back] of [
  ["Lighthouse", "Climb to the beacon", "Beacon", "Go back down"],
  ["Coffee Shop", "Go upstairs", "Book Room", "Go downstairs"],
  ["Ski Lodge", "Climb to the attic", "Attic", "Go back down"],
  ["Phone Office", "A loose panel?", "Command Room", "Back to the phones"],
  ["Night Club", "Go upstairs", "Dance Lounge", "Go downstairs"],
  ["Night Club", "A hollow speaker?", "Boiler Room", "Climb back up"],
  ["Hotel", "Lift to the spa", "Spa", "Back to the lobby"],
  ["Hotel", "Lift to the roof", "Rooftop", "Back to the lobby"],
  ["Mine Shack", "Into the cave", "Underground Pool", "To the mine"],
  ["Mine Shack", "Down into the mine", "Cave Mine", "Up to the Mine Shack"],
] as const) {
  test(`the ${beyond} is reached from inside, and leads back`, async ({ page }) => {
    await visit(page, name)
    const before = await settledPicture(() => picture(page))
    const skyBefore = await sky(page)
    await page.screenshot({ path: `test-results/door-${name.replaceAll(" ", "")}.png` })

    await room(page, name).getByRole("button", { name: way }).click()
    await arrivedIn(page, beyond)
    await settledPicture(() => picture(page), before)
    await page.screenshot({ path: `test-results/beyond-${beyond.replaceAll(" ", "")}.png` })

    await expect(room(page, beyond).getByRole("button", { name: back })).toBeFocused()
    await page.keyboard.press("Enter")
    await expect(room(page, name).getByRole("button", { name: way })).toBeVisible()
    await expect.poll(async () => (await sky(page)).equals(skyBefore)).toBe(true)
    await page.keyboard.press("Escape")
    await expect(room(page, name)).toBeHidden()
  })
}

test("the mine and the Night Club are joined underground", async ({ page }) => {
  await visit(page, "Mine Shack")
  await page.getByRole("button", { name: "Into the cave" }).click()
  await page.getByRole("button", { name: "To the boiler room" }).click()
  await page.getByRole("button", { name: "Climb back up" }).click()
  await expect(room(page, "Night Club").getByRole("button", { name: "A hollow speaker?" })).toBeVisible()
  await page.getByRole("button", { name: "Back to the island" }).click()
  await expect(page.getByRole("dialog")).toHaveCount(0) // straight out, not by way of the mine
})

test("the room on show stays when the next one doesn't download", async ({ context }) => {
  const page = await context.newPage() // not the usual page, which fails on any error
  await page.route("**/bookRoom*.glb", (route) => route.abort())
  await visit(page, "Coffee Shop")
  const upstairs = page.getByRole("button", { name: "Go upstairs" })
  await upstairs.click()
  await expect(room(page, "Coffee Shop").getByRole("status")).toHaveText(/The door is stuck/)
  await page.unroute("**/bookRoom*.glb")
  await upstairs.click()
  await arrivedIn(page, "Book Room")
})

test("the stairs themselves lead upstairs, and show where they go when pointed at", async ({ page }) => {
  await visit(page, "Coffee Shop")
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
  await visit(page, "Ski Lodge")
  await expect(page.locator(".door")).toHaveCount(6) // the stairs, the front door, the fishing door and three tables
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
  await visit(page, "Hotel")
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

/** What a picture of the middle of the room shows at 20 by 20 points spread evenly over it, or more, each as red, green and blue. */
async function colors(page: Page, across = 20, down = 20): Promise<number[][]> {
  const bytes = (await picture(page)).toString("base64")
  return page.evaluate(
    async ({ base64, wide, high }) => {
      const file = Uint8Array.from(atob(base64), (character) => character.charCodeAt(0))
      const image = await createImageBitmap(new Blob([file]))
      const context = new OffscreenCanvas(wide, high).getContext("2d")!
      context.imageSmoothingEnabled = false
      context.drawImage(image, 0, 0, wide, high)
      const { data } = context.getImageData(0, 0, wide, high)
      return Array.from({ length: wide * high }, (_, i) => Array.from(data.slice(i * 4, i * 4 + 3)))
    },
    { base64: bytes, wide: across, high: down },
  )
}

const brightness = (points: number[][]) => points.flat().reduce((sum, value) => sum + value, 0) / (points.length * 3)

test("the Night Club is dark, and the next room is as bright as ever", async ({ page }) => {
  await visit(page, "Igloo")
  const before = brightness(await colors(page))
  await page.getByRole("button", { name: "Go outside" }).click()
  await goInside(page, "Night Club")
  await arrivedIn(page, "Night Club")
  expect(brightness(await colors(page))).toBeLessThan(before * 0.75)
  await page.getByRole("button", { name: "Go outside" }).click()
  await goInside(page, "Igloo")
  await arrivedIn(page, "Igloo")
  expect(Math.abs(brightness(await colors(page)) - before)).toBeLessThan(before * 0.1)
})

test("the Night Club's floor changes color with the music", async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "no-preference" })
  await visit(page, "Night Club")
  /** The glowing colors seen at each point so far. */
  const seen = Array.from({ length: 400 }, () => new Set<string>())
  const changing = async () => {
    const now = await colors(page)
    for (const [i, color] of now.entries())
      if (Math.max(...color) > 230 && Math.max(...color) - Math.min(...color) > 150) seen[i]!.add(color.join())
    return seen.filter(({ size }) => size > 2).length
  }
  // It ends as soon as that is seen, but without a graphics card each look can take ten seconds, and it takes several.
  await expect.poll(changing, { timeout: 150_000 }).toBeGreaterThan(15)
})

test("the dance floor below shows through the window in the Dance Lounge's floor", async ({ page }) => {
  await visit(page, "Night Club")
  await page.getByRole("button", { name: "Go upstairs" }).click()
  await arrivedIn(page, "Dance Lounge")
  const tiles = async () => (await colors(page, 300, 280)).filter((color) => color.join() === "192,24,72").length
  await expect.poll(tiles).toBeGreaterThan(20)
})

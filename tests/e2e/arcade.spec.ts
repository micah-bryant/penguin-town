import type { Locator, Page } from "@playwright/test"
import { expect, test } from "./fixtures"
import { arrivedIn, room, selected, storeIsland } from "./parts"
import { onScreen } from "./tiles"

// The arcade machines in the Dance Lounge, the Coffee Shop and the Ski Lodge. Their rules have unit tests; these are
// about the machine around them.

/** Goes to a machine in the Dance Lounge, or in the ground floor of another building, and opens it. */
async function openMachine(page: Page, name: string, building: "nightClub" | "coffeeShop" | "skiLodge" = "nightClub") {
  await storeIsland(page, [{ type: building, x: 21, z: 21, rotation: 0 }])
  await page.goto("")
  await page.mouse.click(...onScreen(page, 21, 21, 0.4))
  await selected(page).getByRole("button", { name: "Go inside" }).click()
  if (building === "nightClub") {
    await page.getByRole("button", { name: "Go upstairs" }).click()
    await arrivedIn(page, "Dance Lounge")
    await page.screenshot({ path: "test-results/arcade-room.png" })
  }
  await page.getByRole("button", { name: `Play ${name}` }).click()
  return room(page, name)
}

/** Starts a new game whose "random" numbers are always the same, from then on. */
async function newGameWithRandom(machine: Locator, random: number) {
  await machine.getByRole("button", { name: "New game" }).evaluate((button: HTMLButtonElement, value) => {
    const { random: real } = Math
    Math.random = () => value
    button.click()
    Math.random = real
  }, random)
}

test("Coffee Catch is in the Coffee Shop: bags are caught, and dropped off at the platform", async ({ page }) => {
  const machine = await openMachine(page, "Coffee Catch", "coffeeShop")
  await expect(machine).toContainText("Lives 3 · Bags 0 of 25")
  await machine.getByRole("button", { name: "Start" }).click()
  await newGameWithRandom(machine, 0.45) // only bags, thrown the shortest way, to 71 of 100 across
  const screen = machine.getByRole("application")
  const { width, height } = (await screen.boundingBox())!
  const platform = { x: width * 0.05, y: height / 2 }
  await screen.hover({ position: { x: width * 0.71, y: height / 2 } })
  await expect(machine).toContainText(/Score [1-9]/)
  await screen.hover({ position: platform }) // the penguin follows to the platform, before its arms are too full
  await expect(async () => {
    await screen.click({ position: platform })
    await expect(machine).toContainText(/Bags [1-5] of 25/, { timeout: 1000 })
  }).toPass()
  await page.screenshot({ path: "test-results/arcade-coffeeCatch.png" })
})

test("in Fishing Hole, in the Ski Lodge, the hook follows the pointer down into the water, and a click above the ice lands the fish", async ({
  page,
}) => {
  const machine = await openMachine(page, "Fishing Hole", "skiLodge")
  await machine.getByRole("button", { name: "Start" }).click()
  await newGameWithRandom(machine, 0) // only fish, at a depth of 24 out of 63
  await expect(machine).toContainText("Worms 3 · Fish 0")
  const screen = machine.getByRole("application")
  const { width, height } = (await screen.boundingBox())!
  await screen.hover({ position: { x: width / 2, y: (height * 24) / 63 } })
  await expect(machine).toContainText("A fish bites!")
  await page.screenshot({ path: "test-results/arcade-fishingHole.png" })
  await screen.click({ position: { x: width / 2, y: height * 0.05 } }) // lifted out with the hook, and landed
  await expect(machine).toContainText("Worms 3 · Fish 1")
})

test("Cold Feet is played with the arrow keys, and closing the machine keeps the game", async ({ page }) => {
  const machine = await openMachine(page, "Cold Feet")
  await machine.getByRole("application").press("ArrowRight") // nothing moves before the start
  await machine.getByRole("button", { name: "Start" }).click()
  await expect(machine).toContainText("Level 1 · Score 0")
  for (const key of "rrululdl") await page.keyboard.press(`Arrow${{ l: "Left", r: "Right", u: "Up", d: "Down" }[key]}`)
  await expect(machine).toContainText("Level 2 · Score 140")
  await page.screenshot({ path: "test-results/arcade-coldFeet.png" })

  await machine.getByRole("button", { name: "Close" }).click()
  await page.getByRole("button", { name: "Play Cold Feet" }).click()
  await expect(machine).toContainText("Level 2 · Score 140")
  await machine.getByRole("button", { name: "Go on" }).click()
  await expect(machine.getByRole("button", { name: "Pause" })).toBeVisible()
})

test("in Snow Invaders, holding the space bar throws snowballs", async ({ page }) => {
  const machine = await openMachine(page, "Snow Invaders")
  await machine.getByRole("button", { name: "Start" }).click()
  await page.keyboard.down("Space")
  await expect(machine).not.toContainText("Score 0")
  await page.screenshot({ path: "test-results/arcade-snowInvaders.png" })
  await page.keyboard.up("Space")

  /** Whether the picture on the screen changes while the page draws ten more. */
  const isMoving = () =>
    machine.getByRole("application").evaluate(async (screen: HTMLCanvasElement) => {
      const before = screen.toDataURL()
      for (let i = 0; i < 10; i++) await new Promise(requestAnimationFrame)
      return screen.toDataURL() !== before
    })
  expect(await isMoving()).toBe(true)
  await machine.getByRole("button", { name: "Pause" }).click()
  expect(await isMoving()).toBe(false)
  await page.keyboard.press("Enter")
  expect(await isMoving()).toBe(true)
  await machine.getByRole("heading").click() // the keys no longer go to the screen, so it waits
  expect(await isMoving()).toBe(false)
})

test("in Star Run, the space bar fires", async ({ page }) => {
  const machine = await openMachine(page, "Star Run")
  await expect(machine).toContainText("Lives 3 · Shots 4")
  await machine.getByRole("button", { name: "Start" }).click()
  await page.keyboard.press("Space")
  await expect(machine).toContainText(/Shots 3|Level 2/) // a hit clears the first level
  await page.screenshot({ path: "test-results/arcade-starRun.png" })
})

test("in Nuts & Gears, a tap picks a part and a second one puts it back", async ({ page }) => {
  const machine = await openMachine(page, "Nuts & Gears")
  await machine.getByRole("button", { name: "Start" }).click()
  await machine.getByRole("button", { name: "New game" }).evaluate((button: HTMLButtonElement) => {
    const { random } = Math
    Math.random = () => 0 // every part has one nut, and the number to make is two
    button.click()
    Math.random = random
  })
  await expect(machine).toContainText("0 of 2")
  const screen = machine.getByRole("application")
  const { width, height } = (await screen.boundingBox())!
  const part = { position: { x: width / 2, y: height - 10 } }
  await screen.click(part)
  await expect(machine).toContainText("1 of 2")
  await page.screenshot({ path: "test-results/arcade-nutsAndGears.png" })
  await screen.click(part)
  await expect(machine).toContainText("0 of 2")
})

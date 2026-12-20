import type { Page } from "@playwright/test"
import { expect, test } from "./fixtures"
import { arrivedIn, room, selected, storeIsland } from "./parts"
import { onScreen } from "./tiles"

// The arcade machines in the Dance Lounge. Their rules have unit tests; these are about the machine around them.

async function openMachine(page: Page, name: string) {
  await storeIsland(page, [{ type: "nightClub", x: 21, z: 21, rotation: 0 }])
  await page.goto("")
  await page.mouse.click(...onScreen(page, 22, 22, 0.4))
  await selected(page).getByRole("button", { name: "Go inside" }).click()
  await page.getByRole("button", { name: "Go upstairs" }).click()
  await arrivedIn(page, "Dance Lounge")
  await page.screenshot({ path: "test-results/arcade-room.png" })
  await page.getByRole("button", { name: `Play ${name}` }).click()
  return room(page, name)
}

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

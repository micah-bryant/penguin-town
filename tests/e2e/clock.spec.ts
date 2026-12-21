import { readFileSync } from "node:fs"
import type { Page } from "@playwright/test"
import { START_VIEW } from "../../src/render/scene"
import { GRID_SIZE, type Rotation } from "../../src/sim/grid"
import { expect, test } from "./fixtures"
import { selected, settledPicture, storeIsland } from "./parts"
import { onScreen } from "./tiles"

/** The middle of the clock's screen, as the Snow Forts model marks it: across, up and forward from its middle. */
function screenInModel(): [number, number, number] {
  const file = readFileSync("src/models/snowForts.glb")
  const { nodes } = JSON.parse(file.toString("utf8", 20, 20 + file.readUInt32LE(12))) as {
    nodes: { name: string; translation: [number, number, number] }[]
  }
  return nodes.find(({ name }) => /^clock-\d+$/.test(name))!.translation
}

/** Puts the Snow Forts down with its clock in the middle of the view, then goes as close as the camera can. */
async function lookAtClock(page: Page, rotation: Rotation): Promise<[number, number]> {
  const [across, up, forward] = screenInModel()
  const turned = rotation === 0 ? [across, forward] : [-across, -forward] // turned around, the screen faces north
  const [, , middle] = START_VIEW.target
  // The fort's middle is in the middle of its 3 by 4 tiles, and the clock should be where the camera looks.
  const x = Math.round(GRID_SIZE / 2 - 1.5 - turned[0]!)
  const z = Math.round(GRID_SIZE / 2 + middle - 2 - turned[1]!)
  await storeIsland(page, [{ type: "snowForts", x, z, rotation }])
  await page.goto("")
  await page.mouse.move(640, 360)
  await page.mouse.wheel(0, -5000) // as close as it goes
  const [, height, back] = START_VIEW.position
  const near = 8 / Math.hypot(height, back - middle)
  if (rotation === 2) {
    // Goes around to the north side, half a turn: dragging across the whole height of the view turns it once.
    await page.mouse.down({ button: "right" })
    await page.mouse.move(640 + 360, 360, { steps: 10 })
    await page.mouse.up({ button: "right" })
  }
  const camera = [0, height * near, middle + (back - middle) * near * (rotation === 2 ? -1 : 1)] as const
  const screenX = x + 1.5 + turned[0]! - 0.5 // onScreen counts from the middle of a tile
  const screenZ = z + 2 + turned[1]! - 0.5
  return onScreen(page, screenX, screenZ, up, camera)
}

const showsTime = async (page: Page, time: string) => page.clock.setFixedTime(`2026-12-20T${time}:00`)

for (const rotation of [0, 2] as const) {
  test(`the Snow Forts' clock shows the time on this device, turned ${rotation * 90} degrees`, async ({ page }) => {
    await showsTime(page, "16:57")
    const [x, y] = await lookAtClock(page, rotation)
    // Pictures to look at, closer around the clock.
    const look = (time: string) =>
      page.screenshot({
        path: `test-results/clock-${rotation}-${time}.png`,
        clip: { x: x - 160, y: y - 100, width: 320, height: 200 },
      })
    const screen = () => page.screenshot({ clip: { x: x - 30, y: y - 18, width: 60, height: 36 } })
    // The tower below the screen, and what stands around it.
    const around = () => page.screenshot({ clip: { x: x - 150, y: y + 35, width: 300, height: 150 } })
    const before = { screen: await settledPicture(screen), around: await around() }
    await look("4.57")

    await showsTime(page, "00:05") // the widest it gets
    expect((await settledPicture(screen, before.screen)).equals(before.screen)).toBe(false)
    expect((await around()).equals(before.around)).toBe(true)
    await look("12.05")

    // Tapping the clock picks the fort. While it is moved, and once it is gone, no time is left in the air.
    const noTimeShows = async (time: string) => {
      const earlier = await settledPicture(screen)
      await showsTime(page, time)
      const later = await settledPicture(screen)
      expect(later.equals(earlier)).toBe(true)
      return later
    }
    await page.mouse.click(x, y)
    await expect(selected(page)).toContainText("Snow Forts")
    await selected(page).getByRole("button", { name: "Move", exact: true }).click()
    const moving = await noTimeShows("00:15")
    await page.keyboard.press("Escape") // puts it back, with its clock
    const back = await settledPicture(screen, moving)
    await page.mouse.click(x, y)
    await selected(page).getByRole("button", { name: "Remove" }).click()
    await expect(selected(page)).toBeHidden()
    expect((await settledPicture(screen, back)).equals(back)).toBe(false)
    await noTimeShows("00:25")
  })
}

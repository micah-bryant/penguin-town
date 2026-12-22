import { readFileSync } from "node:fs"
import type { Page } from "@playwright/test"
import { expect, test } from "./fixtures"
import { settledPicture } from "./parts"
import { goToFrontOf, onScreen, onThing, standing } from "./tiles"

/** The middle of the clock's screen, as the Snow Forts model marks it: across, up and forward from its middle. */
function screenInModel(): [number, number, number] {
  const file = readFileSync("src/models/snowForts.glb")
  const { nodes } = JSON.parse(file.toString("utf8", 20, 20 + file.readUInt32LE(12))) as {
    nodes: { name: string; translation: [number, number, number] }[]
  }
  return nodes.find(({ name }) => /^clock-\d+$/.test(name))!.translation
}

const showsTime = (page: Page, time: string) => page.clock.setFixedTime(`2026-12-20T${time}:00`)

test("the Snow Forts' clock shows the time on this device", async ({ page }) => {
  await showsTime(page, "16:57")
  await page.goto("")
  const forts = standing("snowForts")
  const [across, up, forward] = screenInModel()
  const camera = await goToFrontOf(page, forts, across, -forward)
  const [x, y] = onScreen(page, ...onThing(forts, across, -forward), up * forts.size, camera)
  // Pictures to look at, closer around the clock.
  const look = (time: string) =>
    page.screenshot({
      path: `test-results/clock-${time}.png`,
      clip: { x: x - 160, y: y - 100, width: 320, height: 200 },
    })
  const screen = () => page.screenshot({ clip: { x: x - 30, y: y - 18, width: 60, height: 36 } })
  // The tower below the screen, and what stands around it.
  const around = () => page.screenshot({ clip: { x: x - 150, y: y + 35, width: 300, height: 150 } })
  const before = { screen: await settledPicture(screen), around: await around() }
  await look("4.57")

  await showsTime(page, "00:05") // the widest it gets
  await settledPicture(screen, before.screen)
  expect((await around()).equals(before.around)).toBe(true)
  await look("12.05")

  await showsTime(page, "16:57")
  await expect.poll(async () => (await screen()).equals(before.screen)).toBe(true)
})

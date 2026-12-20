import type { Page } from "@playwright/test"
import { expect, test } from "./fixtures"
import { hud, selected, settledPicture, storeIsland } from "./parts"
import { onScreen } from "./tiles"

type Finger = [x: number, y: number]

const build = (page: Page) => page.getByRole("navigation", { name: "Build" })
const placing = (page: Page) => page.getByRole("region", { name: "Placing" })
const tapTile = (page: Page, x: number, z: number) => page.touchscreen.tap(...onScreen(page, x, z))

/** Presses, drags and lifts any number of fingers together. Each finger is a list of points. */
async function drag(page: Page, ...fingers: Finger[][]) {
  const cdp = await page.context().newCDPSession(page)
  const points = (step: number) => fingers.map((path, id) => ({ id, x: path[step]![0], y: path[step]![1] }))
  // Real fingers never land at exactly the same moment.
  for (let count = 1; count <= fingers.length; count++) {
    await cdp.send("Input.dispatchTouchEvent", { type: "touchStart", touchPoints: points(0).slice(0, count) })
  }
  for (let step = 1; step < fingers[0]!.length; step++) {
    await cdp.send("Input.dispatchTouchEvent", { type: "touchMove", touchPoints: points(step) })
  }
  await cdp.send("Input.dispatchTouchEvent", { type: "touchEnd", touchPoints: [] })
}

async function expectTile(page: Page, x: number, z: number, name: string | undefined) {
  await tapTile(page, x, z)
  if (name) await expect(selected(page)).toContainText(name)
  else await expect(selected(page)).toBeHidden()
}

test.beforeEach(async ({ page }) => {
  await page.goto("")
})

test("builds, turns, moves and sells using only taps", async ({ page }) => {
  await build(page).getByRole("button", { name: "Pizza Parlor" }).tap()
  await tapTile(page, 14.25, 12.25)
  await page.screenshot({ path: "test-results/touch-placing.png" })
  await placing(page).getByRole("button", { name: "Rotate" }).tap()
  await placing(page).getByRole("button", { name: "Place" }).tap()
  await expect(placing(page)).toBeHidden() // there can only be one
  await expect(build(page)).toBeVisible()

  await expectTile(page, 13, 13, undefined) // would be covered if it hadn't turned
  await expectTile(page, 14, 13, "Pizza Parlor")
  await page.screenshot({ path: "test-results/touch-selected.png" })
  await selected(page).getByRole("button", { name: "Move" }).tap()
  await tapTile(page, 18, 18)
  await placing(page).getByRole("button", { name: "Place" }).tap()
  await expect(selected(page)).toContainText("Pizza Parlor")
  await expectTile(page, 14, 12, undefined)
  await expectTile(page, 18, 18, "Pizza Parlor")
  await selected(page).getByRole("button", { name: "Sell" }).tap()
  await expectTile(page, 18, 18, undefined)
})

test("a tap alone builds nothing until it is confirmed", async ({ page }) => {
  const igloo = build(page).getByRole("button", { name: "Igloo" })
  await igloo.tap()
  await tapTile(page, 14, 12)
  await placing(page).getByRole("button", { name: "Done" }).tap()
  await expectTile(page, 14, 12, undefined)
  await igloo.tap()
  await tapTile(page, 14, 12)
  await placing(page).getByRole("button", { name: "Place" }).tap()
  await expect(placing(page).getByRole("button", { name: "Place" })).toBeDisabled() // until the next tap
  await placing(page).getByRole("button", { name: "Done" }).tap()
  await expectTile(page, 14, 12, "Igloo")
})

test("one finger draws a path and a tap adds one tile", async ({ page }) => {
  await build(page).getByRole("button", { name: "Path" }).tap()
  await drag(page, [onScreen(page, 13, 10), onScreen(page, 14, 12), onScreen(page, 18, 18)])
  await tapTile(page, 18, 10)
  await placing(page).getByRole("button", { name: "Done" }).tap()
  await page.screenshot({ path: "test-results/touch-path.png" })
  for (const [x, z] of [
    [13, 10],
    [14, 12],
    [16, 15],
    [18, 18],
    [18, 10],
  ] as const)
    await expectTile(page, x, z, "Path")
})

test("two fingers move the camera without drawing", async ({ page }) => {
  const canvas = page.locator("#view")
  await build(page).getByRole("button", { name: "Path" }).tap()
  const before = await settledPicture(() => canvas.screenshot())
  // Pinch out and back in, ending with the camera where it started.
  const left: Finger[] = [
    [150, 400],
    [100, 400],
    [150, 400],
  ]
  const right: Finger[] = [
    [250, 400],
    [300, 400],
    [250, 400],
  ]
  await drag(page, left.slice(0, 2), right.slice(0, 2))
  await expect.poll(async () => (await canvas.screenshot()).equals(before)).toBe(false)
  await drag(page, left.slice(1), right.slice(1))
  await placing(page).getByRole("button", { name: "Done" }).tap()
  await expect(hud(page)).toContainText("500 coins")
})

/** Every button on show is on the page, large enough for a finger and not covered by something else. */
async function expectUsableControls(page: Page, name: string) {
  const { width, height } = page.viewportSize()!
  await page.screenshot({ path: `test-results/touch-${width}-${name}.png` })
  const boxes = await page.locator(".panel button:visible, .door:visible").evaluateAll((buttons) =>
    buttons.map((button) => {
      button.scrollIntoView({ block: "nearest", inline: "nearest" })
      const { left, top, right, bottom } = button.getBoundingClientRect()
      const onTop = document.elementFromPoint((left + right) / 2, (top + bottom) / 2)
      const behindDialog = document.querySelector("dialog[open]")?.contains(button) === false
      return {
        label: button.textContent,
        left,
        top,
        right,
        bottom,
        covered: !behindDialog && !button.contains(onTop),
      }
    }),
  )
  expect(boxes.length).toBeGreaterThan(0)
  const finger = 43.9 // 44, but positions on the page aren't exact
  const bad = boxes.filter(
    ({ left, top, right, bottom, covered }) =>
      covered ||
      right - left < finger ||
      bottom - top < finger ||
      left < 0 ||
      top < 0 ||
      right > width ||
      bottom > height,
  )
  expect(bad).toEqual([])
}

for (const [width, height] of [
  [360, 640],
  [740, 360],
] as const) {
  test(`every control fits and is easy to tap at ${width}x${height}`, async ({ page }) => {
    await page.setViewportSize({ width, height })
    const check = (name: string) => expectUsableControls(page, name)
    await check("menu")
    await page.getByText("Happiness 50%").tap()
    await check("happiness")
    await page.getByText("Happiness 50%").tap()
    await page.getByRole("button", { name: "Island menu" }).tap()
    await check("dialog")
    await page.getByRole("dialog").getByRole("button", { name: "Close" }).tap()
    await build(page).getByRole("button", { name: "Coffee Shop" }).tap()
    await check("placing")
    await placing(page).getByRole("button", { name: "Place" }).tap()
    await page.touchscreen.tap(width / 2, height / 2)
    await expect(selected(page)).toContainText("Coffee Shop")
    await check("selected")
    // The panel must not hide what it describes.
    const panel = (await selected(page).boundingBox())!
    const covered =
      width / 2 > panel.x &&
      width / 2 < panel.x + panel.width &&
      height / 2 > panel.y &&
      height / 2 < panel.y + panel.height
    expect(covered).toBe(false)
    await selected(page).getByRole("button", { name: "Go inside" }).tap()
    await expect(page.getByRole("dialog").getByRole("status")).toBeHidden()
    await check("inside")
    await page.getByRole("button", { name: "Go upstairs" }).tap()
    await expect(page.getByRole("dialog", { name: "Book Room" }).getByRole("status")).toBeHidden()
    await check("upstairs")
    await page.getByRole("button", { name: "Back to the island" }).tap()
    await expect(page.getByRole("dialog")).toBeHidden()
    await expect(selected(page)).toContainText("Coffee Shop")
  })
  test(`rooms with two doors have room for both buttons at ${width}x${height}`, async ({ page }) => {
    const objects = [
      { type: "hotel", x: 10, z: 14, rotation: 0, level: 1 },
      { type: "nightClub", x: 15, z: 14, rotation: 0, level: 1 },
    ]
    await storeIsland(page, JSON.stringify({ version: 2, coins: 0, objects }))
    await page.reload()
    await page.setViewportSize({ width, height })
    const visit = async (x: number, ...labels: string[]) => {
      await page.touchscreen.tap(...onScreen(page, x, 15, 0.4))
      await selected(page).getByRole("button", { name: "Go inside" }).tap()
      for (const label of ["", ...labels]) {
        if (label) await page.getByRole("button", { name: label }).tap()
        await expect(page.locator(".door")).toHaveCount(2)
        await expect(page.getByRole("dialog").getByRole("status")).toBeHidden()
        await expectUsableControls(page, `doors-${label || x}`)
      }
      await page.getByRole("button", { name: "Back to the island" }).tap()
    }
    await visit(10)
    await visit(16, "A hollow speaker?", "To the pool")
  })
}

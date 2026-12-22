import type { Locator, Page } from "@playwright/test"
import { expect, test } from "./fixtures"
import { arrivedIn, expectInReach, FINGER, goInside, room, settledPicture, stopTime } from "./parts"
import { onScreen, snowBefore, standing } from "./tiles"

type Finger = [x: number, y: number]

const list = (page: Page) => page.getByRole("dialog", { name: "Go inside" })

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

test.beforeEach(async ({ page }) => {
  await page.goto("")
})

test("a tap on a building goes inside, and one on the snow doesn't", async ({ page }) => {
  const club = standing("nightClub") // nothing stands in front of it
  await page.touchscreen.tap(...onScreen(page, ...snowBefore(club)))
  await expect(page.getByRole("dialog")).toHaveCount(0)
  await page.touchscreen.tap(...onScreen(page, club.x, club.z, 0.4))
  await arrivedIn(page, "Night Club")
})

test("one finger dragging and two fingers move the view, and don't go into the building they are on", async ({
  page,
}) => {
  await stopTime(page)
  const view = () => page.locator("#view").screenshot()
  const club = standing("nightClub")
  const [x, y] = onScreen(page, club.x, club.z, 0.4)
  const start = await settledPicture(view)
  // Two fingers that only touch move nothing, and going into a building isn't what they mean either.
  await drag(page, [[x, y]], [[x + 100, y + 100]])
  await expect(page.getByRole("dialog")).toHaveCount(0)
  // The first finger stays on the building while the second one goes away from it, which comes closer.
  const second: Finger[] = [
    [x + 100, y + 100],
    [x + 110, y + 130],
    [x + 120, y + 160],
  ]
  await drag(
    page,
    second.map((): Finger => [x, y]),
    second,
  )
  await expect(page.getByRole("dialog")).toHaveCount(0)
  const closer = await settledPicture(view, start)

  await page.reload() // back to where the view starts
  await stopTime(page)
  // The building comes along with one finger, so it is still under it at the end.
  await drag(page, [
    [x, y],
    [x + 20, y + 10],
    [x + 40, y + 20],
  ])
  await expect(page.getByRole("dialog")).toHaveCount(0)
  await settledPicture(view, closer)
  await page.touchscreen.tap(x + 40, y + 20)
  await arrivedIn(page, "Night Club")
})

test("buttons stay clear of a notch, on the island and in rooms", async ({ page }) => {
  await page.setViewportSize({ width: 740, height: 360 })
  const cdp = await page.context().newCDPSession(page)
  await cdp.send("Emulation.setSafeAreaInsetsOverride", { insets: { left: 59, top: 20, bottom: 21 } })
  const expectClear = async (name: string) => {
    const { x, y } = (await page.getByRole("button", { name }).boundingBox())!
    expect(x).toBeGreaterThan(59)
    expect(y).toBeGreaterThan(20)
  }
  await expectClear("Buildings")
  await goInside(page, "Igloo")
  await arrivedIn(page, "Igloo")
  await expectClear("Back to the island")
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
  const bad = boxes.filter(
    ({ left, top, right, bottom, covered }) =>
      covered ||
      right - left < FINGER ||
      bottom - top < FINGER ||
      left < 0 ||
      top < 0 ||
      right > width ||
      bottom > height,
  )
  expect(bad).toEqual([])
}

/** A dialog may be longer than a phone held sideways, but never wider. */
const expectNoSideways = async (dialog: Locator) =>
  expect(await dialog.evaluate((element) => element.scrollWidth - element.clientWidth)).toBe(0)

for (const [width, height] of [
  [360, 640],
  [740, 360],
] as const) {
  test(`every control fits and is easy to tap at ${width}x${height}`, async ({ page }) => {
    await page.setViewportSize({ width, height })
    const check = (name: string) => expectUsableControls(page, name)
    await check("island")
    await page.getByRole("button", { name: "Buildings" }).tap()
    await check("buildings")
    await expectNoSideways(list(page))
    await list(page).getByRole("button", { name: "Close" }).tap()
    await expect(page.getByRole("dialog")).toHaveCount(0)
    await page.getByRole("button", { name: "Buildings" }).tap()
    await list(page).getByRole("button", { name: "Coffee Shop" }).tap()
    await arrivedIn(page, "Coffee Shop")
    await check("inside")
    await page.getByRole("button", { name: "Go upstairs" }).tap()
    await arrivedIn(page, "Book Room")
    await check("upstairs")
    await page.getByRole("button", { name: "Back to the island" }).tap()
    await expect(page.getByRole("dialog")).toHaveCount(0)
  })
  test(`the music's controls and credits fit at Christmas at ${width}x${height}`, async ({ page }) => {
    await page.setViewportSize({ width, height })
    await page.goto("?christmas=on")
    await expectUsableControls(page, "christmas")
    const slider = (await page.getByRole("slider", { name: "Music volume" }).boundingBox())!
    expect(slider.x + slider.width).toBeLessThan(width)
    await page.getByRole("button", { name: "Buildings" }).tap()
    await list(page).getByText("Christmas music").tap()
    await expect(list(page).getByRole("listitem").last()).toBeVisible()
    await expectUsableControls(page, "credits")
    await expectNoSideways(list(page))
  })
  test(`every arcade machine fits and has buttons to tap at ${width}x${height}`, async ({ page }) => {
    await page.setViewportSize({ width, height })
    await goInside(page, "Night Club")
    await page.getByRole("button", { name: "Go upstairs" }).tap()
    await arrivedIn(page, "Dance Lounge")
    for (const name of ["Snow Invaders", "Star Run", "Cold Feet", "Nuts & Gears"]) {
      await page.getByRole("button", { name: `Play ${name}` }).tap()
      await expectInReach(room(page, name), width, height)
      const pad = room(page, name).locator(".pad button")
      expect(await pad.count()).toBe(await pad.filter({ visible: true }).count())
      const screen = (await room(page, name).getByRole("application").boundingBox())!
      const frame = (await room(page, name).boundingBox())!
      expect(screen.x + screen.width).toBeLessThan(frame.x + frame.width - 10) // inside the edge of the dialog
      await page.screenshot({ path: `test-results/arcade-${width}-${name.split(" ")[0]}.png` })
      await room(page, name).getByRole("button", { name: "Close" }).tap()
    }
    await page.getByRole("button", { name: "Play Star Run" }).tap()
    await room(page, "Star Run").getByRole("button", { name: "Start" }).tap()
    await room(page, "Star Run").getByRole("button", { name: "Fire" }).tap()
    await expect(room(page, "Star Run")).toContainText(/Shots 3|Level 2/) // a hit clears the first level
  })
  test(`the machines downstairs fit, and are played by touching the game itself at ${width}x${height}`, async ({
    page,
  }) => {
    await page.setViewportSize({ width, height })
    for (const [building, name] of [
      ["Coffee Shop", "Coffee Catch"],
      ["Ski Lodge", "Fishing Hole"],
    ] as const) {
      await goInside(page, building)
      await arrivedIn(page, building)
      await page.getByRole("button", { name: `Play ${name}` }).tap()
      await expectInReach(room(page, name), width, height)
      await expect(room(page, name).locator(".pad button")).toHaveCount(0) // a finger moves on the screen itself
      await page.screenshot({ path: `test-results/arcade-${width}-${name.split(" ")[0]}.png` })
      await room(page, name).getByRole("button", { name: "Close" }).tap()
      await page.getByRole("button", { name: "Back to the island" }).tap()
    }
  })
  test(`doors, panel and table stay apart inside at ${width}x${height}`, async ({ page }) => {
    await page.setViewportSize({ width, height })
    /** Goes into a building, and then through doors. Each step is a button and the room it leads to. */
    const visit = async (building: string, ...steps: [button: string, name: string][]) => {
      const check = async (name: string) => {
        await arrivedIn(page, name)
        await expectUsableControls(page, name.replaceAll(" ", ""))
      }
      await goInside(page, building)
      await check(building)
      for (const [button, name] of steps) {
        await page.getByRole("button", { name: button }).tap()
        await check(name)
      }
      await page.getByRole("button", { name: "Back to the island" }).tap()
    }
    await visit("Hotel")
    await visit("Ski Lodge")
    await visit("Night Club", ["A hollow speaker?", "Boiler Room"], ["To the pool", "Underground Pool"])
  })
}

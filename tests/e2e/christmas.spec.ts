import type { Page } from "@playwright/test"
import { expect, test } from "./fixtures"
import { arrivedIn, goInside, room } from "./parts"

// Christmas is decided by the date, so these tests choose it in the address instead.

/** Which Christmas decorations and songs the page asked for, by file name. */
let fetched: string[]

test.beforeEach(async ({ page }) => {
  fetched = []
  page.on("request", (request) => {
    const file = request.url().match(/\/(\w+)-[\w-]+\.(mp3|glb)$/)
    if (file) fetched.push(`${file[1]}.${file[2]}`)
  })
  // Keeps every player that is asked to play, so that the test can see what is playing.
  await page.addInitScript(() => {
    const players = new Set<HTMLMediaElement>()
    const { play } = HTMLMediaElement.prototype
    HTMLMediaElement.prototype.play = function (this: HTMLMediaElement) {
      players.add(this)
      return play.call(this)
    }
    // And every mixer the page makes, so that the test can see how loud it plays the songs.
    const mixers: { context: AudioContext; gain: GainNode }[] = []
    const { createGain } = AudioContext.prototype
    AudioContext.prototype.createGain = function (this: AudioContext) {
      const gain = createGain.call(this)
      mixers.push({ context: this, gain })
      return gain
    }
    Object.assign(window, {
      playing: () => [...players].filter((player) => !player.paused).map(({ src }) => src),
      asked: () => players.size,
      loudness: () => mixers.map(({ gain }) => gain.gain.value),
      pauseMixers: () => Promise.all(mixers.map(({ context }) => context.suspend())),
      mixersRunning: () => mixers.map(({ context }) => context.state === "running"),
    })
  })
})

/** The files of the songs playing right now. */
const playing = (page: Page) =>
  page.evaluate(() =>
    (window as unknown as { playing(): string[] }).playing().map((src) => src.match(/\/(\w+)-[\w-]+\.mp3$/)?.[1]),
  )
const BRIGHT = [
  "weWishYouAMerryChristmas",
  "jingleBells",
  "deckTheHalls",
  "upOnAHousetop",
  "danceOfTheSugarPlumFairies",
  "angelsWeHaveHeardOnHigh",
]
const CALM = ["silentNight", "jingleBellsCalm", "ohChristmasTree"]
const expectPlaying = (page: Page, songs: string[]) =>
  expect.poll(async () => (await playing(page)).filter((song) => songs.includes(song!)).length).toBe(1)
const expectSilence = (page: Page) => expect.poll(() => playing(page)).toEqual([])
/** The island's mute button and volume slider, at the top. */
const mute = (page: Page) => page.getByRole("region", { name: "Island" }).getByRole("button", { name: "Mute music" })
const volume = (page: Page) =>
  page.getByRole("region", { name: "Island" }).getByRole("slider", { name: "Music volume" })
/** How loud each mixer the page has made plays the songs. */
const loudness = (page: Page) => page.evaluate(() => (window as unknown as { loudness(): number[] }).loudness())
const mixersRunning = (page: Page) =>
  page.evaluate(() => (window as unknown as { mixersRunning(): boolean[] }).mixersRunning())

test("outside Christmas there is no music and nothing Christmassy is downloaded", async ({ page }) => {
  await page.goto("?christmas=off")
  await page.keyboard.press("Shift")
  await expect(page.getByRole("button", { name: "Buildings" })).toBeVisible()
  await expect(page.getByRole("button", { name: "Mute music" })).toHaveCount(0)
  expect(fetched.filter((file) => file === "penguin.glb")).toHaveLength(1) // and not its Christmas decoration
  expect(fetched.filter((file) => /giantSnowman|logCabin/.test(file))).toEqual([]) // which stand there only then
  expect(fetched.filter((file) => file.endsWith(".mp3"))).toEqual([])
  await page.getByRole("button", { name: "Buildings" }).click()
  await expect(page.getByText("Christmas music")).toHaveCount(0)
})

test("at Christmas the decorations come, and the music starts with the first key or tap", async ({ page }) => {
  await page.goto("?christmas=on")
  // A model and its decoration have the same file name, in two folders. The game waits for both before it starts.
  expect(fetched.filter((file) => file === "penguin.glb")).toHaveLength(2)
  expect(fetched.filter((file) => file === "nightClub.glb")).toHaveLength(2)
  expect(fetched).toEqual(expect.arrayContaining(["giantSnowman.glb", "logCabin.glb"]))
  expect(fetched.filter((file) => file.endsWith(".mp3"))).toEqual([])
  await page.keyboard.press("Shift")
  await expectPlaying(page, BRIGHT)
  // One song at a time. A browser may ask for one file in several parts.
  expect(new Set(fetched.filter((file) => file.endsWith(".mp3"))).size).toBe(1)
})

test("every song is credited, with its license", async ({ page }) => {
  await page.goto("?christmas=on")
  await page.getByRole("button", { name: "Buildings" }).click()
  await page.getByText("Christmas music").click()
  const credits = page.getByRole("listitem").filter({ has: page.getByRole("link", { name: /^CC BY/ }) })
  await expect(credits).toHaveCount(BRIGHT.length + CALM.length)
})

test("a first click on Mute music never starts a song", async ({ page }) => {
  await page.goto("?christmas=on")
  await mute(page).click()
  await expect(mute(page)).toHaveAttribute("aria-pressed", "true")
  // Once the page has done what the click set going, no player was ever asked to play.
  await page.evaluate(() => new Promise((done) => setTimeout(done)))
  expect(await page.evaluate(() => (window as unknown as { asked(): number }).asked())).toBe(0)
  expect(fetched.filter((file) => file.endsWith(".mp3"))).toEqual([])
})

test("the volume is remembered, and sets how loud the songs play", async ({ page }) => {
  await page.goto("?christmas=on")
  await expect(volume(page)).toHaveValue("70")
  await volume(page).fill("20")
  await page.reload()
  await expect(volume(page)).toHaveValue("20")
  await page.keyboard.press("Shift")
  await expectPlaying(page, BRIGHT)
  // One mixer, at the remembered volume: loudness goes with its square, so that each step sounds alike.
  expect(await loudness(page)).toEqual([expect.closeTo(0.04, 3)])
  await volume(page).fill("50")
  await expect.poll(() => loudness(page)).toEqual([expect.closeTo(0.25, 2)])
})

test("while the music is muted its mixer rests, and goes on when it is unmuted", async ({ page }) => {
  await page.goto("?christmas=on")
  await page.keyboard.press("Shift")
  await expect.poll(() => mixersRunning(page)).toEqual([true])
  await mute(page).click()
  await expect.poll(() => mixersRunning(page)).toEqual([false])
  await mute(page).click()
  await expect.poll(() => mixersRunning(page)).toEqual([true])
  await expectPlaying(page, BRIGHT)
})

test("turning the volume while muted unmutes the music", async ({ page }) => {
  await page.goto("?christmas=on")
  await mute(page).click()
  await expect(mute(page)).toHaveAttribute("aria-pressed", "true")
  await volume(page).fill("40")
  await expect(mute(page)).toHaveAttribute("aria-pressed", "false")
  await expectPlaying(page, BRIGHT)
})

test("after a phone pauses the music's mixer, as when the page is hidden, the next tap or key brings it back", async ({
  page,
}) => {
  await page.goto("?christmas=on")
  await page.keyboard.press("Shift")
  await expectPlaying(page, BRIGHT)
  await page.evaluate(() => (window as unknown as { pauseMixers(): Promise<void> }).pauseMixers())
  expect(await mixersRunning(page)).toEqual([false])
  await page.keyboard.press("Shift")
  await expect.poll(() => mixersRunning(page)).toEqual([true])
})

test("muting and the volume are the same on the island and in rooms, and muting is remembered", async ({ page }) => {
  await page.goto("?christmas=on")
  await mute(page).click()
  await expect(mute(page)).toHaveAttribute("aria-pressed", "true")
  await expectSilence(page)

  await page.reload()
  await page.keyboard.press("Shift")
  await expect(mute(page)).toHaveAttribute("aria-pressed", "true")
  await goInside(page, "Night Club")
  await arrivedIn(page, "Night Club")
  const roomMute = room(page, "Night Club").getByRole("button", { name: "Mute music" })
  await expect(roomMute).toHaveAttribute("aria-pressed", "true")
  await expectSilence(page)
  await roomMute.click()
  await expectPlaying(page, BRIGHT)
  await room(page, "Night Club").getByRole("slider", { name: "Music volume" }).fill("30")
  await page.getByRole("button", { name: "Back to the island" }).click()
  await expect(mute(page)).toHaveAttribute("aria-pressed", "false")
  await expect(volume(page)).toHaveValue("30")
})

test("the Coffee Shop plays the calm songs, upstairs too, and the island's song goes on afterwards", async ({
  page,
}) => {
  await page.goto("?christmas=on")
  await page.keyboard.press("Shift")
  await expectPlaying(page, BRIGHT)
  const [islandSong] = await playing(page)
  await goInside(page, "Coffee Shop")
  await arrivedIn(page, "Coffee Shop")
  await expectPlaying(page, CALM)
  expect(await playing(page)).toHaveLength(1)
  const [coffeeSong] = await playing(page)
  await page.getByRole("button", { name: "Go upstairs" }).click()
  await arrivedIn(page, "Book Room")
  await expect.poll(() => playing(page)).toEqual([coffeeSong]) // the same song goes on
  await page.getByRole("button", { name: "Back to the island" }).click()
  await expect.poll(() => playing(page)).toEqual([islandSong])
})

test("the music waits while A Dark Room is open, as it has sounds of its own", async ({ page }) => {
  await page.addInitScript(() => {
    if (window === window.top)
      localStorage["penguin-town:a-dark-room:gameState"] ??= '{"playStats":{"audioAlertShown":true}}'
  })
  await page.goto("?christmas=on")
  await goInside(page, "Night Club")
  await page.getByRole("button", { name: "A hollow speaker?" }).click()
  await arrivedIn(page, "Boiler Room")
  await expectPlaying(page, BRIGHT)
  await page.getByRole("button", { name: "Play A Dark Room" }).click()
  await expectSilence(page)
  await room(page, "A Dark Room").getByRole("button", { name: "Close" }).click()
  await expectPlaying(page, BRIGHT)
})

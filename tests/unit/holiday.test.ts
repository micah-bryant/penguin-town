import { expect, test } from "vitest"
import { moodOf, shuffle, type Song, SONGS } from "../../src/music/christmas"
import { isChristmas } from "../../src/sim/holiday"

/** Whether it is Christmas at noon on a day, with nothing asked for in the address. */
const day = (year: number, month: number, date: number) => isChristmas(new Date(year, month - 1, date, 12), "")

test("it is Christmas from the first to the thirtieth of December, every year", () => {
  expect(day(2026, 11, 30)).toBe(false)
  expect(day(2026, 12, 1)).toBe(true)
  expect(day(2026, 12, 25)).toBe(true)
  expect(day(2026, 12, 30)).toBe(true)
  expect(day(2026, 12, 31)).toBe(false)
  expect(day(2027, 1, 1)).toBe(false)
  expect(day(2031, 12, 15)).toBe(true)
})

test("the address can turn Christmas on or off on any day", () => {
  const july = new Date(2026, 6, 4)
  const christmasDay = new Date(2026, 11, 25)
  expect(isChristmas(july, "?christmas=on")).toBe(true)
  expect(isChristmas(christmasDay, "?christmas=off")).toBe(false)
  expect(isChristmas(christmasDay, "?christmas=maybe")).toBe(true)
})

test("the Coffee Shop and the Book Room above it have the calm songs, and everywhere else the bright ones", () => {
  expect(moodOf("coffeeShop")).toBe("calm")
  expect(moodOf("bookRoom")).toBe("calm")
  expect(moodOf("island")).toBe("bright")
  expect(moodOf("pizzaParlor")).toBe("bright")
})

test("there are songs of both moods", () => {
  for (const mood of ["calm", "bright"] as const) expect(SONGS.some((song) => song.mood === mood)).toBe(true)
})

const BRIGHT = SONGS.filter((song) => song.mood === "bright")
const byTitle = (songs: readonly Song[]) => songs.toSorted((a, b) => a.title.localeCompare(b.title))

test("a shuffled list has every song once", () => {
  for (const pick of [0, 0.3, 0.99]) expect(byTitle(shuffle(BRIGHT, undefined, () => pick))).toEqual(byTitle(BRIGHT))
})

test("a shuffled list doesn't start with the song that just played", () => {
  // A random number that is always 0 shuffles the second song to the front.
  expect(shuffle(BRIGHT, undefined, () => 0)[0]).toBe(BRIGHT[1])
  const order = shuffle(BRIGHT, BRIGHT[1], () => 0)
  expect(order[0]).not.toBe(BRIGHT[1])
  expect(byTitle(order)).toEqual(byTitle(BRIGHT))
})

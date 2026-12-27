import { CHRISTMAS } from "../christmas"
import type { Costume } from "../sim/plan"
import type { Bits } from "./held"
import type { Place } from "./penguins"

const [BLACK, FISH, GLOW, GOLD, PAPER, PINK, RED, SHIRT, SNOW, WAVE] = [
  0x2b2b2f, 0xf08a35, 0xffd23e, 0xe8b830, 0xfdfbf2, 0xec5fa8, 0xd8322e, 0x2f62c0, 0xf8fbff, 0x3f9fe0,
]

/** What a penguin has on, and what of that goes with its `head`. Hats are left out at Christmas, when everybody has one already. */
const COSTUMES: Record<Costume, (bits: Bits, head: Place) => void> = {
  // It shows from the front and from the sides.
  apron: (bits) => bits.add("ball", BLACK, 0, 0.14, 0.02, 0.35, 0.3, 0.35),
  // The same in green, with a cup on it.
  coffeeApron(bits) {
    bits.add("ball", 0x2f8a5a, 0, 0.14, 0.02, 0.35, 0.3, 0.35)
    bits.add("box", PAPER, 0.01, 0.16, 0.19, 0.065, 0.05, 0.02)
    bits.add("box", PAPER, -0.035, 0.165, 0.187, 0.03, 0.025, 0.02)
  },
  // Golden buttons, and a small red cap with a golden band.
  bellhop(bits, head) {
    for (const up of [0.12, 0.19, 0.26]) for (const side of [-0.05, 0.05]) bits.add("ball", GOLD, side, up, 0.165, 0.03)
    if (CHRISTMAS) return
    bits.from(head)
    bits.add("stick", GOLD, 0, 0.43, -0.01, 0.2, 0.025)
    bits.add("stick", RED, 0, 0.45, -0.01, 0.19, 0.07)
  },
  // Two balls of snow up to its face, with a carrot, buttons, a scarf and a black hat.
  snowman(bits, head) {
    bits.add("ball", SNOW, 0, 0.17, 0, 0.5, 0.36, 0.48)
    bits.add("ball", SNOW, 0, 0.29, -0.01, 0.38, 0.2, 0.36)
    for (const up of [0.13, 0.2]) bits.add("ball", BLACK, 0, up, 0.235, 0.035)
    bits.add("stick", RED, 0, 0.3, -0.01, 0.4, 0.035, 0.39)
    bits.add("box", RED, 0.08, 0.25, 0.19, 0.05, 0.13, 0.02, -0.25)
    bits.from(head).add("cone", FISH, 0, 0.36, 0.16, 0.06, 0.2, 0.06, Math.PI / 2)
    if (!CHRISTMAS) addTopHat(bits)
  },
  // A bow tie and a top hat.
  dandy(bits, head) {
    for (const side of [-1, 1])
      bits.add("cone", RED, side * 0.075, 0.27, 0.165, 0.08, 0.08, 0.04, 0, 0, side * (Math.PI / 2))
    bits.add("ball", RED, 0, 0.27, 0.17, 0.035)
    if (!CHRISTMAS) addTopHat(bits.from(head))
  },
  // A striped scarf and a paper hat.
  party(bits, head) {
    bits.add("stick", WAVE, 0, 0.23, 0, 0.37, 0.03, 0.35)
    bits.add("stick", GLOW, 0, 0.26, 0, 0.35, 0.03, 0.33)
    bits.add("box", WAVE, 0.09, 0.17, 0.15, 0.05, 0.13, 0.02, -0.1)
    if (CHRISTMAS) return
    bits.from(head)
    bits.add("cone", PINK, 0, 0.44, 0, 0.2, 0.24)
    bits.add("stick", GLOW, 0, 0.5, 0, 0.155, 0.025)
    bits.add("ball", GLOW, 0, 0.68, 0, 0.06)
  },
  // A feather boa and tall pink hair.
  diva(bits, head) {
    for (let k = 0; k < 10; k++) {
      const a = (k / 10) * Math.PI * 2
      bits.add("ball", k % 2 ? PINK : 0xf6a8cf, Math.sin(a) * 0.17, 0.27 + (k % 2) * 0.015, Math.cos(a) * 0.16, 0.1)
    }
    if (CHRISTMAS) return
    bits.from(head)
    for (const [side, up, ahead, size] of HAIR) bits.add("ball", PINK, side, up, ahead, size)
  },
  // A cape with a white collar, and a crown.
  royal(bits, head) {
    bits.add("cone", RED, 0, 0.02, -0.06, 0.46, 0.34, 0.36)
    bits.add("ball", RED, 0, 0.18, -0.045, 0.38, 0.32, 0.33)
    for (let k = 0; k < 7; k++) {
      const a = Math.PI * (0.55 + (k / 6) * 0.9)
      bits.add("ball", PAPER, Math.sin(a - Math.PI) * -0.17, 0.29, Math.cos(a) * 0.15, 0.08)
    }
    if (CHRISTMAS) return
    bits.from(head)
    bits.add("stick", GOLD, 0, 0.45, 0, 0.2, 0.05)
    for (let k = 0; k < 5; k++) {
      const a = (k / 5) * Math.PI * 2
      bits.add("cone", GOLD, Math.sin(a) * 0.08, 0.49, Math.cos(a) * 0.08, 0.06, 0.08)
    }
  },
  // A blue shirt with a white band and a number.
  hockeyShirt(bits) {
    bits.add("ball", SHIRT, 0, 0.17, 0, 0.385, 0.3, 0.385)
    bits.add("stick", PAPER, 0, 0.1, 0, 0.36, 0.025, 0.36)
    for (const side of [-0.035, 0.035]) bits.add("box", PAPER, side, 0.19, 0.182, 0.035, 0.07, 0.02)
  },
  // Long and striped, both ends hanging down before it.
  scarf(bits) {
    bits.add("stick", FISH, 0, 0.235, 0, 0.37, 0.028, 0.35)
    bits.add("stick", PAPER, 0, 0.262, 0, 0.35, 0.02, 0.33)
    for (const side of [-0.05, 0.06])
      for (const k of [0, 1, 2])
        bits.add("box", k % 2 ? PAPER : FISH, side, 0.215 - k * 0.045, 0.185, 0.055, 0.045, 0.02, 0, 0, side * 1.5)
  },
  // A red dress with a white collar and a wide skirt.
  cheerDress(bits) {
    bits.add("ball", RED, 0, 0.18, 0, 0.38, 0.28, 0.38)
    bits.add("cone", RED, 0, 0.04, 0, 0.5, 0.42, 0.48)
    bits.add("stick", PAPER, 0, 0.03, 0, 0.5, 0.015, 0.48)
    bits.add("stick", PAPER, 0, 0.255, 0, 0.33, 0.02, 0.32)
  },
  // Yellow with black stripes, for races.
  raceVest(bits) {
    bits.add("ball", GLOW, 0, 0.17, 0, 0.385, 0.3, 0.385)
    for (const up of [0.12, 0.2]) bits.add("stick", BLACK, 0, up, 0, 0.385, 0.022, 0.385)
  },
  // A yellow helmet with a brim and a lamp.
  miner(bits, head) {
    if (!CHRISTMAS) addHelmet(bits.from(head), ON_HEAD, 0xe8b83a, 0xf6d878)
  },
  // The same in orange, from the trough of the Cave Mine.
  digger(bits, head) {
    if (!CHRISTMAS) addHelmet(bits.from(head), ON_HEAD)
  },
  // A dark blue hat with its brim turned up on three sides, in gold.
  tricorn(bits, head) {
    if (CHRISTMAS) return
    bits.from(head)
    bits.add("ball", 0x27335e, 0, 0.42, -0.01, 0.23, 0.17, 0.23)
    bits.add("stick", 0x27335e, 0, 0.415, -0.01, 0.3, 0.012, 0.3)
    for (const turn of [Math.PI / 6, Math.PI / 2 + Math.PI / 3, -Math.PI / 2]) {
      const [side, ahead] = [Math.sin(turn) * 0.118, Math.cos(turn) * 0.118 - 0.01]
      bits.add("box", 0x313f73, side, 0.455, ahead, 0.25, 0.085, 0.014, -0.22, turn)
      bits.add("box", GOLD, side * 1.09, 0.494, ahead * 1.09, 0.255, 0.012, 0.02, -0.22, turn)
    }
  },
  // Red with white dots, and knotted behind.
  bandana(bits, head) {
    if (CHRISTMAS) return
    bits.from(head)
    bits.add("ball", RED, 0, 0.405, -0.008, 0.245, 0.17, 0.245)
    for (let k = 0; k < 7; k++) {
      const a = (k / 7) * Math.PI * 2 + 0.3
      bits.add("ball", PAPER, Math.sin(a) * 0.098, 0.445, Math.cos(a) * 0.098 - 0.008, 0.024)
    }
    bits.add("ball", RED, 0, 0.4, -0.135, 0.05)
    for (const side of [-1, 1])
      bits.add("cone", RED, side * 0.035, 0.32, -0.16, 0.06, 0.085, 0.025, 0.3, 0, side * 0.35)
  },
  // Glasses for films in three dimensions, as the shop's fish wears them.
  movie(bits, head) {
    bits.from(head)
    bits.add("box", PAPER, 0, 0.39, 0.12, 0.19, 0.08, 0.012)
    for (const side of [-1, 1]) {
      bits.add("box", side < 0 ? WAVE : RED, side * 0.045, 0.39, 0.128, 0.07, 0.05, 0.01)
      bits.add("box", PAPER, side * 0.092, 0.4, 0.06, 0.012, 0.03, 0.12)
    }
  },
}
/** Where the balls are that the pink hair is made of, and how large: to the left, up, ahead, across. */
const HAIR = [
  [0, 0.52, -0.02, 0.22],
  [0.08, 0.46, -0.04, 0.17],
  [-0.08, 0.46, -0.04, 0.17],
  [0.02, 0.63, -0.03, 0.17],
  [0, 0.45, -0.1, 0.18],
] as const

function addTopHat(bits: Bits) {
  bits.add("stick", BLACK, 0, 0.44, -0.01, 0.25, 0.015)
  bits.add("stick", BLACK, 0, 0.45, -0.01, 0.18, 0.13)
}

/** How high the brim of a helmet is on somebody's head. */
const ON_HEAD = 0.415

/** A helmet with a brim and a lamp, its brim so high up. */
export function addHelmet(bits: Bits, up: number, shell = 0xf0841a, light = 0xffb04a) {
  bits.add("stick", shell, 0, up, 0, 0.31, 0.014, 0.33)
  bits.add("ball", shell, 0, up + 0.005, 0, 0.26, 0.2, 0.27)
  bits.add("ball", light, 0, up + 0.01, 0, 0.05, 0.215, 0.275)
  bits.add("stick", 0x545064, 0, up + 0.04, 0.1, 0.075, 0.05, 0.075, Math.PI / 2)
  bits.add("glow", 0xfff3c0, 0, up + 0.04, 0.153, 0.058, 0.008, 0.058, Math.PI / 2)
}

/** Adds what it has on, which moves with its body and its head, given where they are. */
export function addCostume(bits: Bits, body: Place, head: Place, costume: Costume) {
  COSTUMES[costume](bits.from(body), head)
}

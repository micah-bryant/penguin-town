import { BALL } from "../sim/ball"
import {
  between,
  BLEND,
  BREW,
  CALL,
  CAN,
  COOKING,
  DRESSING,
  DUEL,
  HELMET,
  HONOR,
  HOOPS,
  MOPPING,
  leverAt,
  LIGHTS,
  lightsAt,
  LIMBO,
  type Pose,
  RACE,
  RALLY,
  REACH,
  SHOVELING,
  SPYING,
  steered,
  STORY,
  STOKING,
  SWITCH,
  THROW,
  turnOf,
  TURNS,
  TYPING,
  WINCH,
  winched,
  WIPE,
} from "../sim/pose"

/** Standing upright. Angles are in radians, distances in tiles. */
export const STANDING = {
  /** Turns all of it away from where it is heading. */
  turn: 0,
  lift: 0,
  /** How high it is off the ground, its feet too. */
  hop: 0,
  /** The body: forward, toward its left, and taller. */
  bow: 0,
  lean: 0,
  stretch: 0,
  /** Flippers: away from the body, and toward the front. */
  leftOut: 0,
  leftForward: 0,
  rightOut: 0,
  rightForward: 0,
  /** Feet: toward the front, and toes up. */
  leftStep: 0,
  leftToes: 0,
  rightStep: 0,
  rightToes: 0,
  /** The head, on top of what the body does: toward its left, down, tilted to its left, and how far its eyes are shut. */
  look: 0,
  nod: 0,
  cock: 0,
  lids: 0,
}

/** How a penguin holds itself. */
export type Stance = typeof STANDING

const FULL_TURN = Math.PI * 2
/** Each foot takes so many steps on a tile, and so long ones that it hardly slides while it is down. */
const STEPS_PER_TILE = 2.3
const STRIDE = 0.092
/** A throw repeats after this many seconds. */
const THROW_SECONDS = THROW.every
/** When the ball is picked up, let go of, and lands. */
const SCOOP = 0.5
const RELEASE = 1.05
const LANDING = THROW.lands
/** How steeply a snowball goes up when it has to clear a wall. */
const LOB = 1.3

/** Seconds between waves in the stands. */
const CHEER = 7
/** Seconds between bites of the fish, and when it bites. */
const FISHING = { every: 9, bite: 6 }

const clamp = (share: number) => Math.min(1, Math.max(0, share))

/** Goes from 0 to 1 after `start`, stays there, and is back at `end`. Either way takes some seconds. */
const upFor = (t: number, start: number, end: number, takes: number) =>
  between(t, start, start + takes) - between(t, end - takes, end)

/** Goes from 0 to 1 and back as `t` goes from `start` to `end`, and is 0 outside. */
export function during(t: number, start: number, end: number): number {
  return t <= start || t >= end ? 0 : Math.sin((Math.PI * (t - start)) / (end - start))
}

/** The flippers at the keys of a keyboard or a typewriter, `busy` from 0 to 1. */
function tapKeys(time: number, stance: Stance, busy = 1) {
  const key = Math.sin(time * 15) * 0.13 * busy
  stance.leftForward = 1 + key
  stance.rightForward = 1 - key
  stance.leftOut = stance.rightOut = -0.17
}

/** Where a foot is that goes forward through the air in the first half of a step and back on the ground in the second, -1 to 1. */
const stepping = (step: number) => {
  const share = step - Math.floor(step)
  return share < 0.5 ? -Math.cos(share * FULL_TURN) : 3 - 4 * share
}

/** From foot to foot, the weight over the one that is down, and higher in the middle of each step. */
function waddle(steps: number, stance: Stance, stride = 0.05) {
  const swing = Math.sin(steps * FULL_TURN)
  stance.lean = -swing * 0.11
  stance.lift = swing * swing * 0.016
  stance.leftStep = stepping(steps) * stride
  stance.leftToes = Math.max(0, swing) * 0.55
  stance.rightStep = stepping(steps + 0.5) * stride
  stance.rightToes = Math.max(0, -swing) * 0.55
}

function sit(stance: Stance) {
  stance.lift = -0.025
  stance.leftStep = stance.rightStep = 0.1
  stance.leftToes = stance.rightToes = 1.2
  stance.leftOut = stance.rightOut = 0.15
}

/** How far the rod is pulled up, 0 to 1. */
export const pulling = (time: number) => clamp((time % FISHING.every) - FISHING.bite)

/** How far a spade is up with its load, 0 to 1. */
export const digging = (time: number) => during(time % 1.8, 0.5, 1.6)

/** With a shovel: how far it is pushed into the earth and lifted out of it, how far around to the heap at its left whoever has it turns, and
 * whether there is a load on it. */
export function shovelAt(time: number) {
  const { pushed, lifted, aside, drops, back, load } = SHOVELING
  const t = time % load
  return {
    push: during(t, 0, lifted),
    held: between(t, pushed, lifted) - between(t, drops + 0.1, back),
    aside: 0.75 * (between(t, lifted - 0.1, aside) - between(t, drops + 0.1, back)),
    isLoaded: t > pushed && t < drops,
    fallen: t > drops && t < back ? (t - drops) / (back - drops) : undefined,
  }
}

/** How high amber is held up, 0 to 1. */
export const marveling = (time: number) => upFor(time, 0.9, 3.8, 0.7)

/** Taking a helmet out of a trough, and putting it on. */
function helmeting(time: number, stance: Stance) {
  const [reach, up] = [during(time, 0, HELMET.there), during(time, HELMET.takes + 0.1, HELMET.lasts)]
  stance.bow = reach * 0.35 - up * 0.05
  stance.leftForward = stance.rightForward = reach * 1.1 + up * 1.5
  stance.leftOut = stance.rightOut = -0.2 * reach + up * 0.15
}

/** How far a mug is up at the beak, 0 to 1. */
export const sipping = (time: number) => upFor(time % 4, 1, 2.6, 0.55)

/** How far up at its beak a slice of pizza is, 0 to 1, and how far a mouth full is chewed. */
export function biting(time: number) {
  const t = time % 3
  return { bite: upFor(t, 0, 1.15, 0.4), chewing: during(t, 1, 2.8) * Math.sin((t - 1) * 10.5) ** 2 }
}

/** How far up lunch is, 0 to 1, how far a mouth full is chewed, and how many bites are gone. */
export function munching(time: number) {
  const t = time % 3.5
  return {
    up: upFor(t, 0, 1.25, 0.42),
    chewing: during(t, 1.1, 3.4) * Math.sin((t - 1.1) * 9.6) ** 2,
    bites: Math.floor((time + 2.8) / 3.5), // while it is at the beak
  }
}

/** How far up a snack is, 0 to 1, and how far a mouth full of it is chewed. */
export function snacking(time: number) {
  const t = time % 2.6
  return { up: upFor(t, 0, 1, 0.35), chewing: during(t, 0.85, 2.5) * Math.sin((t - 0.85) * 11.4) ** 2 }
}

/** How far a flipper has stroked down a pet's back, 0 to 1: slowly there and quickly back, and every fourth time it scratches. */
export function stroking(time: number) {
  const strokes = time / 1.3
  const share = strokes % 1
  if (Math.floor(strokes) % 4 === 3) return 0.5 - Math.cos(share * FULL_TURN * 5) * 0.2 * during(share, 0, 1)
  return 0.5 - Math.cos((share < 0.65 ? share / 1.3 : 0.5 + (share - 0.65) / 0.7) * FULL_TURN) / 2
}

/** How far a line has been read or written, 0 to 1, and back at the start of the next one. */
const alongLine = (time: number, takes: number) => {
  const share = (time % takes) / takes
  return between(share, 0, 0.82) - between(share, 0.82, 1)
}

/**
 * Two before a shelf of hats, one after the other: whether it has a hat on, and which; how far it is turned around in it,
 * and how far its flippers are up at the brim. The other one nods or shakes its head.
 */
export function fitting(time: number) {
  const turnLasts = TURNS.fit
  const round = Math.floor(time / (2 * turnLasts))
  const t = time % (2 * turnLasts)
  const isOn = t > 0.4 && t < turnLasts - 0.4
  const hold = during(t, 0, 0.8) + during(t, turnLasts - 0.8, turnLasts)
  const turn = FULL_TURN * smooth(clamp((t - 1) / 2.6))
  const answers = during(t, turnLasts + 2.2, turnLasts + 4.4)
  const wag = Math.sin((t - turnLasts) * 8) * answers
  const likes = round % 3 !== 1
  return { isOn, round, hold, turn, nod: likes ? Math.abs(wag) * 0.22 : 0, shake: likes ? 0 : wag * 0.4 }
}

const smooth = (share: number) => share * share * (3 - 2 * share)

/** Lying on its belly, its feet up behind it and its head raised a little to see where it is going. */
function lie(stance: Stance) {
  stance.bow = 1.3
  stance.lift = 0.12
  stance.leftStep = stance.rightStep = 0.09
  stance.leftToes = stance.rightToes = 2.2
}

/** Lying on its back, its feet in the air. */
function lieBack(stance: Stance) {
  stance.bow = -1.48
  stance.lift = 0.13
  stance.leftToes = stance.rightToes = 1.35
}

/** How far one flipper is up beside the head, 0 to 1, and out from the body while it wags there. */
function waving(t: number, start: number, end: number, takes: number, wags: number) {
  const up = upFor(t, start, end, takes)
  return { up, out: up * (1.4 - Math.cos((t - start) * wags) * 0.27 * up) }
}

/** The dance from the original game: a waddling turn, two big circles, a wave on each side and two bows. */
function dance(time: number, stance: Stance) {
  const t = ((time * BEAT) / Math.PI / 1.5) % 8 // all of it takes 12 beats
  if (t < 2.6) {
    waddle(t * 2.3, stance)
    stance.turn = (-FULL_TURN / 2) * (between(t, 0.45, 1.05) + between(t, 1.95, 2.55)) // it stays turned away for a second
    stance.leftOut = stance.rightOut = 0.3 + Math.sin(t * FULL_TURN * 2.3 - 0.8) * 0.12
  } else if (t < 4.7) {
    const circle = ((t - 2.6) / 2.1) * FULL_TURN * 2
    stance.lean = Math.sin(circle) * 0.3
    stance.bow = 0.1 - Math.cos(circle) * 0.14
    stance.stretch = Math.cos(circle) * 0.1
    stance.leftForward = stance.rightForward = 0.95 // the tips meet in front of the belly
    stance.leftOut = stance.rightOut = -1.1
    stance.cock = Math.sin(circle - 0.5) * 0.14 // the head comes after
  } else if (t < 6.1) {
    const [left, right] = [waving(t, 4.75, 5.4, 0.14, 26), waving(t, 5.45, 6.1, 0.14, 26)]
    stance.leftOut = left.out + right.up * 0.25
    stance.rightOut = right.out + left.up * 0.25
    stance.lean = (right.up - left.up) * 0.13
    stance.rightToes = left.up * 0.35
    stance.leftToes = right.up * 0.35
  } else {
    const right = during(t, 6.1, 6.6)
    const left = during(t, 6.8, 7.3)
    stance.turn = right * 0.8 - left * 0.8 - during(t, 7.4, 8) * 2.7
    stance.bow = stance.leftForward = stance.rightForward = (right + left) * 1.25 // flippers hang to the floor
    stance.lift = (right + left) * 0.1 // or its belly and bill are in it
  }
  const onBeat = Math.abs(Math.sin(time * BEAT))
  stance.lift += onBeat * 0.012
  stance.nod = 0.07 - onBeat * 0.14
}

/** Telling something, in three phrases. Which flippers go with that changes from one time to the next. */
function explain(which: number, t: number, stance: Stance) {
  const lasts = TURNS.chat
  const at = upFor(t, 0, lasts, 0.45)
  const phrase = during(t, 0.25, 1) + during(t, 1.05, 1.8) * 0.7 + during(t, 1.9, 2.8)
  if (which === 0) {
    stance.leftForward = at * 0.45 + phrase * 0.95
    stance.leftOut = phrase * 0.25
    stance.rightOut = at * 0.12
  } else if (which === 1) {
    stance.leftOut = stance.rightOut = at * 0.2 + phrase * 0.7
    stance.leftForward = stance.rightForward = at * 0.35
  } else {
    stance.rightForward = at * 0.6 + phrase * 0.9
    stance.rightOut = at * 0.3 - phrase * 0.2
    stance.leftOut = at * 0.15
  }
  stance.bow = at * 0.05 + phrase * 0.08
  stance.lean = Math.sin(t * 2.1) * 0.05 * at
  stance.lift = phrase * 0.008
  stance.nod = phrase * 0.08
  stance.cock = Math.sin(t * 2.6) * 0.08 * at
}

/** Listening to that, its head to one side, with a nod now and then, and drawing breath to answer in the end. */
function listen(isLeft: boolean, t: number, stance: Stance) {
  const at = upFor(t, 0, TURNS.chat, 0.5)
  const nods = during(t, 0.8, 1.15) + during(t, 1.2, 1.5) * 0.6 + during(t, 2.2, 2.6)
  stance.bow = at * 0.05 + nods * 0.05
  stance.nod = nods * 0.26
  stance.cock = at * (isLeft ? 0.15 : -0.15)
  stance.lean = at * (isLeft ? 0.03 : -0.03)
  stance.leftForward = stance.rightForward = at * 0.12
  stance.stretch = during(t, TURNS.chat - 0.6, TURNS.chat) * 0.03
}

/** Bends right down for snow, stands up with the flipper back and high, and sweeps it across the body. */
function throwSnowball(time: number, stance: Stance) {
  const t = time % THROW_SECONDS
  const bends = between(t, 0, SCOOP - 0.05) - between(t, 0.58, 0.85)
  const back = between(t, 0.6, 0.85) - between(t, RELEASE - 0.05, RELEASE + 0.08)
  const flings = between(t, RELEASE - 0.05, RELEASE + 0.08) - between(t, RELEASE + 0.05, 1.3)
  const across = between(t, RELEASE + 0.05, 1.3) - between(t, 1.45, 1.9)
  stance.lift = bends * 0.1 // or its belly and bill are in the snow
  stance.bow = bends * 1.25 - back * 0.14 + (flings + across) * 0.35
  stance.leftForward = bends * 1.25 - back * 0.5 + flings * 1.7 + across * 0.9
  stance.leftOut = back * 1.5 - across * 1.1
  stance.rightOut = back * 0.5 // for balance
  stance.rightForward = back * 0.5 - across * 0.4
  stance.leftToes = back * 0.45 // and down with the throw
}

/** The tempo of all who make music or move to it, in radians a second. Whatever they do repeats after a whole number of its beats, which
 * are half a turn each. */
export const BEAT = 4.5

/** How far a musician has turned, and tipped the instrument, in time with the music. */
export function rocking(time: number) {
  return { turn: Math.sin((time * BEAT) / 2) * 0.35, tip: Math.sin(time * BEAT) * 0.3 }
}

/** Where something is, seen from a penguin. All but `ahead` and `up` can be left out. */
export interface Offset {
  ahead: number
  up: number
  /** Toward the penguin's left. */
  side?: number
  turn?: number
  /** Raises what is at the penguin's left and lowers what is at its right. */
  tip?: number
  size?: number
}

/** How far a musician bows, in radians, and how much of that it has bowed right now, 0 to 1. */
export const DEEPEST_BOW = 0.5
export const bowing = (time: number) => during(time % 4.5, 0.6, 2.8)

type Element = "fire" | "water" | "snow"
/** What each element beats. */
const BEATS: Record<Element, Element> = { fire: "snow", snow: "water", water: "fire" }
/** The cards of one of the two in each round, and after those the other one's. */
const CARDS: Element[] = ["fire", "fire", "water", "snow", "snow", "snow", "water", "fire", "fire", "water"]
/** When in a round the winner's card hits the other one. */
export const HIT = 3.3

const cardIn = (k: number) => CARDS[k % CARDS.length]!

/** How far a round of a duel is, in seconds, which card this one plays in it, whether that wins, and how far it bows. */
export function dueling(time: number): { t: number; card: Element; isWinner: boolean; bow: number } {
  const round = Math.floor(time / DUEL.round)
  const card = cardIn(round)
  const t = time - round * DUEL.round
  const isWinner = BEATS[card] === cardIn(round + DUEL.rounds)
  const fall = isWinner ? 0 : during(t, HIT, 5.1) * 0.75
  return { t, card, isWinner, bow: 0.05 + Math.sin(t * 2) * 0.02 + during(t, 5.1, 6) * 0.5 - fall }
}

/** How hard a flask is shaken, 0 to 1, and for how long there has been smoke from it, in a trial of 16 seconds. */
export function mixing(time: number): { shake: number; puff?: number } {
  const t = time % 16
  return t < 11 ? { shake: Math.max(0.4, t / 11) } : { shake: 0, puff: t - 11 }
}

/** How high a flask is just then that is shaken so hard. */
export const shaking = (time: number, shake: number) => Math.sin(time * 13) * 0.04 * shake

/**
 * How high a propeller carries whoever wears it, in tiles: up once its bubble is gone, hovering for a while, and down again,
 * every 10 seconds.
 */
export const propelled = (time: number) => {
  const t = time % 10
  const share = clamp(Math.min(t - 3, 9 - t) / 1.5)
  return share * share * (3 - 2 * share) * (0.5 + Math.sin(t * 5) * 0.03)
}

/** When a runner slides off its treadmill, lies behind it, gets up, climbs back on and starts anew, in seconds. */
export const SPRINT = { slips: 13, lies: 14.2, getsUp: 16, returns: 17.6, ends: 20 }

/** How many steps a runner has taken, how far it has slid off, 0 to 1, and what it is doing. */
export function sprinting(time: number) {
  const t = time % SPRINT.ends
  const running = Math.min(t, SPRINT.slips)
  const returning = Math.max(0, t - SPRINT.returns)
  const slid = clamp((t - SPRINT.slips) / (SPRINT.lies - SPRINT.slips)) - returning / (SPRINT.ends - SPRINT.returns)
  const isOnItsFeet = t < SPRINT.slips || returning > 0
  return { steps: running * (0.8 + running * 0.07) + returning, slid, isOnItsFeet, isUp: t >= SPRINT.getsUp }
}

/** How high a bar with weights is held, 0 at the chest to 1 over the head, every 6 seconds. */
export function pressing(time: number): number {
  const t = time % 6
  const share = clamp(Math.min(t - 1, 5 - t) / 0.9)
  return share * share * (3 - 2 * share)
}

/** How far to the side a hair dryer is held. */
export const drying = (time: number) => Math.sin(time * 2.2) * 0.3

/** How far a paper plane has been swung forward, 0 to 1, whether it has left the flipper, and how far it has flown, 0 to 1. */
export const flying = (time: number) => ({
  aim: clamp((time - 0.7) / 0.25),
  isAway: time > 0.95,
  flown: clamp((time - 0.95) / 3),
})

/** How long each of three tosses takes, in seconds. */
export const TOSS = (COOKING.sauces - COOKING.tosses) / 3
/** How far a pizza chef has turned to the oven right behind, with the peel before it, how far that is in there, and how high it is over
 * the counter on its way, 0 to 1 but for the first. */
export function baking(time: number) {
  const { lifts, turned, bakes, waits, fetches, has, out, back, slides } = COOKING
  return {
    turn: (between(time, lifts + 0.3, turned) - between(time, out, back)) * Math.PI,
    reach:
      between(time, turned, bakes) -
      between(time, bakes, waits) +
      between(time, fetches, has) -
      between(time, has, out),
    up:
      between(time, lifts, lifts + 0.4) -
      between(time, turned - 0.3, turned) +
      between(time, out, out + 0.4) -
      between(time, back, slides),
  }
}

/** A pancake in a pan: how far through the air it is, from 0 to 1, and how hard the pan is jerked for that. */
export function frying(time: number) {
  const t = time % 5.5
  return { up: between(t, 3.6, 4.5) % 1, swings: during(t, 3.2, 4.1) }
}

/** How far around toward the machine a barista has turned, with the cup before it, how far out that is held, 0 to 1, and
 * whether coffee runs into it. */
export function brewing(time: number) {
  const { turned, pours, poured, back, ready, ends } = BREW
  const atMachine = between(time, turned, turned + 0.5) - between(time, poured, poured + 0.5)
  const atCounter = between(time, back, ready) - between(time, ready, ends)
  return {
    turn: (between(time, turned - 0.7, turned) - between(time, back - 0.7, back)) * Math.PI,
    atMachine,
    atCounter,
    isRunning: time > pours && time < poured - 0.3,
  }
}

/** Wiping the counter now and then, so long after the last thing done there: how much it is at that, 0 to 1, and how far to
 * its left the cloth is. */
export const wiping = (idle: number) => ({
  busy: idle > 0 ? Math.min(1, during(idle % WIPE.every, WIPE.from, WIPE.to) * 3) : 0,
  side: Math.sin(idle * 4) * 0.15,
})

function wipe(idle: number, stance: Stance) {
  const { busy, side } = wiping(idle)
  stance.bow += busy * 0.16
  stance.lean += busy * side * 0.5 // all of it goes along with the cloth
  stance.look += busy * side * 1.6
  stance.rightForward += busy * 1.1
  stance.rightOut -= busy * (0.3 + side * 2)
}

/** For how long whoever mixes has had nothing to do, in seconds: while a full glass waits, or since the last one was served. */
export function sinceMixed(time: number) {
  const { filled, slides, ends } = BLEND
  return time < slides ? time - filled : time - ends
}

/**
 * How far whoever has a can from the drinks machine has turned toward the bin with it, and how far that is up at its
 * beak, 0 to 1.
 */
export const drinkingCan = (time: number) => ({
  turn: between(time, CAN.taken + 0.3, CAN.taken + 1.1) * 0.88,
  sip: sipping(Math.max(0, time - CAN.taken - 0.6)),
})

/** How far a receiver is up from its telephone, 0 to 1 at the ear, so long after that rang. */
export const onThePhone = (time: number) =>
  between(time, CALL.picks, CALL.talks) - between(time, CALL.hangsUp, CALL.ends)

/** How brightly the red lamp of the Phone Office shines so long after its telephone began to ring, 0 to 1: it swells twice, once a second. */
export const calling = (time: number) => (time < 2 ? Math.sin(time * Math.PI) ** 2 : 0)

/** When whoever mixes throws each piece of fruit into the blender, and how long that flies, in seconds. */
export const TOSSES = [0.6, 1.6, 2.6]
export const FLIES = 0.8

/** How far somebody has reached out for something, 0 to 1. */
const reaching = (time: number) => between(time, 0, REACH.there) - between(time, REACH.there, REACH.ends)

/** From when on a new page is in the typewriter, in seconds. */
const TYPES = TYPING.torn - TYPING.line * TYPING.lines

/**
 * What an editor is at, and since when: how much of the page there is, in lines, how far the line has got, 0 to 1, and whether
 * the page is good. It throws away every other one.
 */
export function typing(time: number) {
  const t = time % TYPING.ends
  const lines = Math.min(TYPING.lines, Math.max(0, (t - TYPES) / TYPING.line))
  return { t, lines, along: Math.min(1, (lines % 1) / 0.8), isGood: time % (2 * TYPING.ends) >= TYPING.ends }
}
/** How far to the right an editor turns to the basket. */
export const TO_BASKET = 1.2

/** How long whoever tells a story speaks with a high voice, and then as long with a deep one, in seconds. */
const VOICE = 4
/** When the pages of the book of stories are turned: how far over the one in the air is, 0 to 1. */
export const leafing = (time: number) =>
  Math.min(1, (time < STORY.begins ? time : (time - STORY.begins) % (2 * VOICE)) / 0.7)
/** How far it is around from the heap of coal to the fire, how far apart the rungs of a ladder are. */
const [TO_FIRE, RUNG] = [2.7, 0.372]

/**
 * A load of coal, over and over: how far the shovel is pushed into the heap, taken out of it and swung at the fire, each 0 to 1,
 * how far around toward the fire that is, whether there is coal on it, and for how long that has been flying or burning.
 */
export function shoveling(time: number) {
  const { pushed, lifted, aims, throws, lands, back, stands, load } = STOKING
  const t = ((time % load) + load) % load
  return {
    push: during(t, 0, lifted),
    held: between(t, pushed, lifted) - between(t, back - 0.1, stands),
    swing: between(t, aims - 0.05, throws + 0.1) - between(t, throws + 0.2, back - 0.2),
    turn: (between(t, lifted, aims) - between(t, throws + 0.25, back)) * TO_FIRE,
    isLoaded: t > pushed && t < throws,
    flown: t > throws && t < lands ? (t - throws) / (lands - throws) : undefined,
    burns: t > lands ? (t - lands) / (load - lands) : undefined,
  }
}

/**
 * Mopping: how far the mop is out of its bucket, how hard it is at work, and how far whoever has it leans on it, each 0 to 1; how far
 * to the left it is, and how much of the puddle is there, which grows again in each rest.
 */
export function mopping(time: number) {
  const { takes, mops, leans, times, lasts } = MOPPING
  const out = between(time, 0, takes) - between(time, lasts - takes, lasts)
  const t = Math.min(Math.max(0, time - takes), times * (mops + leans) - 0.001) % (mops + leans)
  const busy = between(t, 0, 0.6) - between(t, mops - 0.6, mops)
  const leaning = between(t, mops, mops + 0.6) - between(t, mops + leans - 0.6, mops + leans)
  const puddle = 1 - 0.65 * (between(t, 0.5, mops) - between(t, mops + 0.5, mops + leans))
  return { out, busy, leaning, puddle, side: Math.sin(t * 3.2) * 0.17 * busy }
}

/** How far up at the eye a spyglass is, whether that has it out, and which way whoever has it looks. */
export function spying(time: number) {
  const { up, down, again, round, away, lasts } = SPYING
  const t = time % round
  const isLast = time > 2 * round // when it is not taken down in between
  const out = between(time, 0.2, 0.8) - between(time, lasts - 0.7, lasts - 0.1)
  const low = isLast ? 0 : between(t, down, down + 1) - between(t, again - 1, again)
  const eye = (between(time, 0.8, up) - between(time, away - 0.6, away + 0.6)) * (1 - low)
  return {
    up: eye,
    out,
    turn: Math.sin(time * 0.21) * 1.25 * (between(time, 0, 2) - between(time, lasts - 2.5, lasts)),
  }
}

/** The two maracas, shaken in turn. */
export function maracasAt(time: number): Offset[] {
  return [1, -1].map((side) => ({
    ahead: 0.16,
    side: side * 0.2,
    up: 0.24 + side * Math.sin(time * BEAT * 2) * 0.05,
    tip: -side * 0.35,
  }))
}

/**
 * Where the snowball of a throw is: in the snow, up in the flipper, on its way, or a puff where it hits. One aimed at a
 * height of its own, `hitUp` above the thrower's feet, goes up high first, over the walls of the Snow Forts, or as `lob` says.
 */
export function snowballAt(time: number, distance: number, hitUp?: number, lob = LOB): Offset | undefined {
  const t = time % THROW_SECONDS
  if (t < SCOOP || t > LANDING + 0.25) return undefined
  if (t < RELEASE) {
    const lifted = between(t, 0.58, 0.83) // with the flipper
    const side = 0.16 + lifted * 0.1 + lifted * (1 - lifted) * 0.4
    return { ahead: 0.33 - lifted * 0.33, up: 0.06 + lifted * 0.44, side }
  }
  const way = (t - RELEASE) / (LANDING - RELEASE)
  const end = hitUp ?? 0.25
  const arc = (hitUp === undefined ? 1.6 : lob * distance) * way * (1 - way)
  if (way < 1) return { ahead: distance * way, up: 0.5 + way * (end - 0.5) + arc, side: 0.26 * (1 - way) }
  return { ahead: distance, up: end, size: 1.8 * (1 - (t - LANDING) / 0.25) }
}

/** Where a ball is that is thrown the same way for a pet: at its feet first, and bouncing where it lands in the end. */
export function ballAt(time: number, distance: number): Offset {
  if (time < SCOOP) return { ahead: BALL.ahead, side: BALL.side, up: BALL.radius }
  if (time < LANDING) return snowballAt(time, distance, BALL.radius)!
  const bounces = Math.max(0, 1 - (time - LANDING) / 0.8)
  return { ahead: distance, up: BALL.radius + Math.abs(Math.sin((time - LANDING) * 9)) * bounces * 0.16 }
}

/**
 * How each pose looks. Each function changes a stance that starts as STANDING.
 * `time` is seconds in the pose, or tiles walked for walking.
 */
export const POSES: Record<Pose, (time: number, stance: Stance) => void> = {
  stand() {},
  /** The flippers swing with the other foot, a moment after it. */
  walk(tiles, stance) {
    const steps = tiles * STEPS_PER_TILE
    waddle(steps, stance, STRIDE)
    const swing = Math.cos(steps * FULL_TURN - 0.7)
    stance.bow = 0.05
    stance.leftForward = swing * 0.2
    stance.rightForward = -swing * 0.2
    stance.leftOut = 0.12 - swing * 0.04
    stance.rightOut = 0.12 + swing * 0.04
  },
  /** Its feet go up and down for a while now and then. */
  sit(time, stance) {
    sit(stance)
    const kick = during(time % 13, 5, 9) * Math.sin(time * 5) * 0.22
    stance.leftToes += kick
    stance.rightToes -= kick
  },
  steer(time, stance) {
    sit(stance)
    // Its flippers on the wheel, turning it a little to and fro.
    const turn = Math.sin(time * 1.3) * 0.18
    stance.leftForward = 1.15 + turn
    stance.rightForward = 1.15 - turn
    stance.leftOut = stance.rightOut = -0.2
    stance.bow = 0.06
    stance.lean = -turn // into the turn: the flipper that is higher turns the wheel to the other side
  },
  tow(time, stance) {
    sit(stance)
    // Leaning back and holding on, with a cheer now and then.
    const cheer = during(time % 5, 3, 4.6)
    stance.bow = -0.16
    stance.lean = Math.sin(time * 2.3) * 0.08
    stance.leftForward = 0.9 * (1 - cheer)
    stance.rightForward = 0.9
    stance.leftOut = 0.35 + cheer * (1.3 + Math.sin(time * 14) * 0.15)
    stance.rightOut = 0.35
  },
  /** Up on its toes a little, and leaning away from the flipper that waves. */
  wave(time, stance) {
    const { up, out } = waving(time % 4, 0, 1.75, 0.32, 15)
    stance.leftOut = out
    stance.rightOut = up * 0.22
    stance.lean = up * -0.07
    stance.stretch = up * 0.03
    stance.bow = up * -0.04
    stance.look = up * -0.2 // at whom it waves to, and not at its flipper
    stance.cock = up * 0.13
  },
  dance,
  throw: throwSnowball,
  eat(time, stance) {
    sit(stance)
    const { bite, chewing } = biting(time)
    stance.leftForward = 0.85 + bite * 0.65
    stance.leftOut = -0.5 - bite * 0.1
    stance.rightForward = 0.25 + bite * 0.15
    stance.bow = 0.07 + bite * 0.05 + chewing * 0.02
    stance.nod = chewing * 0.09
  },
  drink(time, stance) {
    sit(stance)
    const sip = sipping(time)
    const enjoys = during(time % 4, 2.5, 3.4)
    stance.leftForward = 0.8 + sip * 0.7
    stance.leftOut = -0.35
    stance.rightForward = 0.15 + sip * 0.2
    stance.bow = -sip * 0.16 + enjoys * 0.04
    stance.stretch = enjoys * 0.025
    stance.cock = enjoys * 0.1
    stance.lids = enjoys
  },
  /** Lunch in both flippers, up at its beak for each bite. */
  munch(time, stance) {
    sit(stance)
    const { up, chewing } = munching(time)
    stance.leftForward = stance.rightForward = 1 + up * 0.35
    stance.leftOut = stance.rightOut = -0.65
    stance.bow = 0.05 + up * 0.07 + chewing * 0.02
    stance.stretch = -up * 0.015
    stance.nod = chewing * 0.1
    stance.cock = during(time % 7, 1.6, 3.4) * 0.1
  },
  /** Trying on a hat and turning around in it, then nodding or shaking its head at the other one's. */
  fit(time, stance) {
    const { turn, hold, nod, shake } = fitting(time)
    stance.turn = turn + shake
    stance.leftOut = stance.rightOut = hold * 1.9
    stance.bow = nod
  },
  doze(time, stance) {
    sit(stance)
    stance.lids = 1
    stance.bow = -0.22 + Math.sin(time * 1.6) * 0.03
    stance.stretch = Math.sin(time * 1.6) * 0.03
  },
  pet(time, stance) {
    const stroke = stroking(time)
    stance.bow = 0.37 + stroke * 0.05
    stance.leftForward = 1.1 + stroke * 0.35
    stance.leftOut = -0.5
    stance.rightForward = 0.3
    stance.rightOut = 0.12
    stance.lean = 0.03 + stroke * 0.03
    stance.cock = Math.sin(time * 0.8) * 0.13
  },
  /** Sitting at a piano and swaying to what it plays, with a glance at the stage now and then. */
  piano(time, stance) {
    sit(stance)
    const beat = Math.sin(time * BEAT)
    stance.leftForward = 1.1 + Math.sin(time * BEAT * 2) * 0.16
    stance.rightForward = 1.1 - Math.sin(time * BEAT * 2) * 0.16
    stance.leftOut = -0.1 + beat * 0.14
    stance.rightOut = -0.1 - beat * 0.14
    stance.lean = beat * 0.06
    stance.bow = 0.06 + Math.sin(time * BEAT * 0.5) * 0.06
    stance.look = during(time % 9, 5, 7.5) * 0.6
  },
  /** One flipper on the lever that dims lights, and a look up at them once that is over. */
  dim(time, stance) {
    const over = lightsAt(time)
    stance.rightForward = 2.2 - over * 0.25
    stance.rightOut = 0.1
    stance.leftForward = 0.75 + Math.sin(time * 2.6) * 0.1
    stance.bow = 0.42 - over * 0.26
    stance.nod = -during(time % LIGHTS.every, 0.2, 2.2) * 0.35
    stance.lean = over * 0.05
  },
  play(time, stance) {
    const beat = Math.sin(time * BEAT * 2)
    stance.leftForward = 0.9 + beat * 0.3
    stance.rightForward = 0.9 - beat * 0.3
    stance.leftOut = stance.rightOut = -0.2
    stance.lean = Math.sin(time * BEAT) * 0.08
  },
  strum(time, stance) {
    stance.turn = rocking(time).turn
    stance.lean = rocking(time).tip * 0.5
    stance.leftOut = 0.1 + rocking(time).tip * 0.6
    stance.leftForward = 0.85
    stance.rightForward = 0.75
    stance.rightOut = -0.35 + Math.sin(time * BEAT * 3) * 0.2
  },
  blow(time, stance) {
    stance.turn = rocking(time).turn
    stance.bow = -0.08 + Math.sin(time * BEAT) * 0.14
    stance.stretch = Math.sin(time * BEAT) * 0.04
    stance.leftForward = stance.rightForward = 0.8
    stance.leftOut = stance.rightOut = -0.1
  },
  shake(time, stance) {
    const beat = Math.sin(time * BEAT * 2)
    waddle((time * BEAT) / FULL_TURN, stance)
    stance.leftForward = 1 + beat * 0.3
    stance.rightForward = 1 - beat * 0.3
    stance.leftOut = stance.rightOut = 0.25
  },
  sway(time, stance) {
    stance.lean = Math.sin((time * BEAT) / 2) * 0.12
    stance.leftOut = 0.5 + Math.sin((time * BEAT) / 2) * 0.4
    stance.rightOut = 0.5 - Math.sin((time * BEAT) / 2) * 0.4
  },
  swing(time, stance) {
    const strike = during(time % (2 * TURNS.swing), 0, 2 * TURNS.swing)
    stance.bow = 0.45 - strike * 0.55
    stance.leftForward = stance.rightForward = 0.7 + strike * 1.5
    stance.leftOut = stance.rightOut = -0.3
  },
  /** Leaning on a jackhammer, which shakes it all over. */
  drill(time, stance) {
    stance.bow = 0.22
    stance.lift = Math.abs(Math.sin(time * 22)) * 0.012
    stance.leftForward = stance.rightForward = 0.95
    stance.leftOut = stance.rightOut = -0.12
  },
  pedal(time, stance) {
    const push = Math.sin(time * 8)
    stance.bow = 0.2
    stance.leftForward = stance.rightForward = 0.8
    stance.leftStep = 0.06 + push * 0.05
    stance.rightStep = 0.06 - push * 0.05
    stance.leftToes = stance.rightToes = 0.4
  },
  /** Racing somebody on the bike beside, faster and faster, until one of them cheers and the other one hangs over the bar. */
  race(time, stance) {
    const t = time % RACE.ahead
    const isRiding = t < RACE.ends
    const pedaled = Math.min(t, RACE.ends)
    this.pedal((pedaled * (5 + pedaled * 0.3)) / 8, stance)
    stance.bow = 0.2 + (pedaled / RACE.ends) * 0.2
    if (isRiding) return void (stance.lean = Math.sin(pedaled * (2.5 + pedaled * 0.15)) * 0.07)
    if (time < RACE.ahead) return void (stance.bow = 0.5 + Math.sin(t * 5) * 0.04)
    this.rejoice(t, stance)
  },
  /** At the hoop: dribbling and throwing the ball when it is its turn, and else watching, cheering or shaking its head, and
   * catching it. */
  hoops(time, stance) {
    const { k, t, isOwn, isMiss, isOver } = turnOf(HOOPS, time)
    const { picks, dribbles, raises, throws, hits, caught } = HOOPS
    if (isOver) return
    if (isOwn) {
      const bends = k === 0 ? during(t, 0, dribbles) : 0
      const holds = k === 0 ? between(t, 0, picks) : 1
      const pats = t > dribbles && t < raises ? Math.abs(Math.sin((t - dribbles) * FULL_TURN)) : 0
      const up = between(t, raises, throws - 0.1)
      const after = between(t, throws + 0.3, throws + 0.9)
      stance.leftForward = stance.rightForward = (holds * 0.95 - pats * 0.3 + up * 1.35) * (1 - after)
      stance.leftOut = stance.rightOut = -0.25 * (1 - after)
      stance.bow = bends * 0.75 + pats * 0.12 - up * (1 - after) * 0.08
      stance.lift = bends * 0.03 + during(t, throws - 0.25, throws + 0.3) * 0.02
      stance.hop = during(t, throws - 0.25, throws + 0.3) * 0.08
      stance.leftToes = stance.rightToes = during(t, throws - 0.25, throws + 0.3) * 0.4
    }
    const moved = during(t, hits + 0.1, hits + 1.5)
    if (isMiss) {
      stance.turn = Math.sin((t - hits) * 9) * 0.4 * moved
      stance.bow += moved * 0.12
    } else {
      stance.hop += moved * Math.abs(Math.sin(t * 9)) * 0.08
      stance.leftOut += moved * 1.7
      stance.rightOut += moved * 1.7
    }
    if (isOwn || k === HOOPS.turns - 1) return
    const catches = between(t, caught - 0.5, caught)
    stance.leftForward = stance.rightForward = catches * 0.95
    stance.leftOut -= catches * 0.25
    stance.rightOut -= catches * 0.25
  },
  /** Turning around once in something new, and else clapping at how the other one looks, or shaking its head. */
  dress(time, stance) {
    const { k, t, isOwn, isOver } = turnOf(DRESSING, time)
    const { back, turned, lasts } = DRESSING
    if (isOver) return
    if (isOwn) {
      const shows = during(t, back, lasts)
      stance.turn = FULL_TURN * between(t, back, turned)
      stance.leftOut = stance.rightOut = shows * 0.8
      return
    }
    const answers = during(t, back + 0.6, lasts - 0.1)
    if (k < 2) return void (stance.turn = Math.sin((t - back) * 8) * 0.4 * answers)
    const apart = Math.abs(Math.sin(t * 8))
    stance.leftForward = stance.rightForward = answers
    stance.leftOut = stance.rightOut = answers * (apart * 0.7 - 1.05)
    stance.lift = answers * Math.abs(Math.sin(t * 8)) * 0.03
  },
  /** Riding a skateboard or a surfboard: knees bent, flippers out for balance. */
  board(time, stance) {
    stance.lift = -0.02
    stance.bow = 0.12
    stance.lean = Math.sin(time * 2.5) * 0.1
    stance.leftOut = 0.7 + Math.sin(time * 2.5) * 0.2
    stance.rightOut = 0.7 - Math.sin(time * 2.5) * 0.2
    stance.leftStep = 0.05
    stance.rightStep = -0.05
  },
  /** Sliding down a slope, flippers out like wings. */
  belly(time, stance) {
    lie(stance)
    stance.leftOut = stance.rightOut = 0.75 + Math.sin(time * 5) * 0.12
  },
  swim(time, stance) {
    lie(stance)
    stance.lift = -0.03
    const kick = Math.sin(time * 14) * 0.15
    stance.leftToes += kick
    stance.rightToes -= kick
    stance.leftOut = stance.rightOut = 0.8 + Math.sin(time * 5) * 0.65
    stance.lean = Math.sin(time * 2.5) * 0.08
  },
  /** Shaking the water off. */
  shiver(time, stance) {
    stance.lean = Math.sin(time * 26) * 0.11
    stance.turn = Math.sin(time * 26 + 1) * 0.1
    stance.leftOut = stance.rightOut = 0.5
  },
  /** Making a snow angel: flippers up and down in the snow. */
  angel(time, stance) {
    lieBack(stance)
    stance.leftOut = stance.rightOut = 0.95 - Math.cos(time * 4) * 0.75
    stance.leftStep = Math.sin(time * 4) * 0.03
    stance.rightStep = -stance.leftStep
  },
  nap(time, stance) {
    lieBack(stance)
    stance.lids = 1
    stance.leftOut = stance.rightOut = 0.3
    stance.stretch = Math.sin(time * 1.6) * 0.03
  },
  /** Rolling a snowball along in front of it. */
  push(time, stance) {
    waddle(time * 1.8, stance)
    stance.bow = 0.42
    stance.leftForward = 1 + Math.sin(time * 11) * 0.25
    stance.rightForward = 1 - Math.sin(time * 11) * 0.25
  },
  lift(time, stance) {
    stance.bow = 0.4 - clamp(time) * 0.45
    stance.leftForward = stance.rightForward = 0.9 + clamp(time) * 0.9
  },
  /** Patting something as tall as itself into shape. */
  decorate(time, stance) {
    stance.lift = during(time % 1.6, 0, 0.4) * 0.05
    stance.leftForward = 1.9 + Math.sin(time * 8) * 0.25
    stance.rightForward = 1.9 - Math.sin(time * 8) * 0.25
  },
  /** Holding a fishing rod, and pulling it up when there is a fish on it. */
  fish(time, stance) {
    const pull = pulling(time)
    stance.bow = 0.08 - pull * 0.3
    stance.leftForward = stance.rightForward = 0.95 + pull * 0.7
    stance.leftOut = stance.rightOut = -0.35
  },
  /** One foot before the other along something narrow. */
  balance(time, stance) {
    waddle(time * 1.1, stance)
    stance.lean = Math.sin(time * 3.1) * 0.13
    stance.leftOut = 1.35 + Math.sin(time * 3.1) * 0.35
    stance.rightOut = 1.35 - Math.sin(time * 3.1) * 0.35
  },
  /** In the air. */
  hop(_, stance) {
    stance.leftOut = stance.rightOut = 1.3
    stance.leftToes = stance.rightToes = 0.5
  },
  /** Skating with a stick held low in both flippers. */
  hockey(time, stance) {
    const push = Math.sin(time * 6)
    stance.bow = 0.22
    stance.lean = push * 0.09
    stance.leftStep = push * 0.07
    stance.rightStep = -push * 0.07
    stance.leftForward = 0.95
    stance.rightForward = 0.7
    stance.leftOut = stance.rightOut = -0.25
  },
  /** Right after a shot or a pass, the stick out in front. */
  shoot(_, stance) {
    stance.bow = 0.05
    stance.lean = -0.12
    stance.leftStep = -0.08
    stance.rightStep = 0.08
    stance.leftForward = 1.35
    stance.rightForward = 1.1
    stance.leftOut = stance.rightOut = -0.25
  },
  /** Hopping with both flippers up. */
  rejoice(time, stance) {
    const high = Math.abs(Math.sin(time * 9))
    stance.hop = high * 0.07
    stance.lift = high * 0.02
    stance.stretch = high * 0.07 - 0.03 // flat where it lands, and long in the air
    stance.leftOut = 1.68 + Math.sin(time * 4.5) * 0.07 // any higher, and they go through a Santa hat
    stance.rightOut = 1.68 - Math.sin(time * 4.5) * 0.07
    stance.leftToes = stance.rightToes = high * 0.4
    stance.lean = Math.sin(time * 4.5) * 0.1
    stance.turn = Math.sin(time * 2.25) * 0.22
    stance.bow = -0.05
    stance.nod = -0.08 + (1 - high) * 0.14
  },
  /** The same with the stick held up in them. */
  celebrate(time, stance) {
    POSES.rejoice(time, stance)
    stance.turn = stance.stretch = stance.bow = 0 // or its flippers leave the stick
  },
  /** Hitting a volleyball each time a rally comes round to it, which is at 0. */
  volley(time, stance) {
    const since = ((time % RALLY) + RALLY) % RALLY
    const hit = Math.max(0, 1 - Math.min(since, RALLY - since) / 0.35)
    stance.lift = hit * 0.02
    stance.hop = hit * 0.1
    stance.bow = 0.1 - hit * 0.15
    stance.leftForward = stance.rightForward = 0.8 + hit * 1.4
    stance.leftOut = stance.rightOut = 0.1
  },
  /** Sitting in the stands, and up with both flippers in the air as the wave comes by. */
  cheer(time, stance) {
    const t = ((time % CHEER) + CHEER) % CHEER
    const up = during(t, 0, 1.1)
    const ready = during(t, CHEER - 0.7, CHEER)
    sit(stance)
    // It watches the wave come from its right and go on to its left, and ducks before it jumps up.
    stance.look = during(t, 1, 2.6) * 0.5 - during(t, CHEER - 1.8, CHEER) * 0.6
    stance.bow = ready * 0.2 - up * 0.08 + during(t, 1, 1.5) * 0.1
    stance.stretch = up * 0.06 - ready * 0.05 - during(t, 1, 1.4) * 0.04
    stance.leftForward = stance.rightForward = ready * -0.35
    stance.lean = up * Math.sin(t * 9) * 0.07
    stance.lift += up * 0.05
    stance.hop = up * 0.07
    stance.leftToes = stance.rightToes = 1.2 * (1 - up)
    stance.leftStep = stance.rightStep = 0.1 * (1 - up)
    stance.leftOut = stance.rightOut = 0.15 + up * 1.6
  },
  /** Talking away, a flipper going. */
  talk(time, stance) {
    const round = Math.floor(time / TURNS.chat)
    explain(round % 3, time - round * TURNS.chat, stance)
    stance.lift += Math.abs(Math.sin(time * 3.5)) * 0.01
  },
  /** Showing visitors round with a flag held up, pointing here and there. */
  guide(time, stance) {
    stance.leftOut = 1.7 + Math.sin(time * 6) * 0.1
    const t = time % 6
    stance.rightForward = during(t, 0, 2.5) * 1.5
    stance.rightOut = during(t, 3, 5.5) * 1.6
    stance.turn = during(t, 3, 5.5) * -0.5
  },
  /** Walking so many tiles with a tray or a pile of things before it, in both flippers. */
  carry(tiles, stance) {
    POSES.walk(tiles, stance)
    POSES.hold(tiles, stance)
    // Level, and leaning back a little against what it carries.
    stance.lean *= 0.45
    stance.lift *= 0.5
    stance.bow = -0.03
  },
  /** Standing with that. */
  hold(_, stance) {
    stance.leftForward = stance.rightForward = 1.05
    stance.leftOut = stance.rightOut = -0.42
  },
  /** Walking so many tiles with something small in its left flipper. */
  bring(tiles, stance) {
    POSES.walk(tiles, stance)
    POSES.keep(tiles, stance)
  },
  /** Standing with that. */
  keep(_, stance) {
    stance.leftForward = 0.85
    stance.leftOut = -0.4
  },
  /** Walking ahead of visitors with the flag up, for so many tiles. */
  lead(tiles, stance) {
    POSES.walk(tiles, stance)
    stance.leftForward = 0
    stance.leftOut = 1.7
  },
  /** A chat between two, who take turns: talking with its flippers, then listening with a nod now and then. */
  chat(time, stance) {
    const round = Math.floor(time / TURNS.chat)
    const t = time - round * TURNS.chat
    if (round % 2 === 0) explain((round / 2) % 3, t, stance)
    else listen(round % 4 === 1, t, stance)
  },
  /** At a board game: leaning over it, and reaching out for a move when it is its turn. */
  ponder(time, stance) {
    sit(stance)
    const turn = TURNS.ponder
    const t = time % (2 * turn)
    const thinking = during(t, turn + 0.6, 2 * turn - 0.6)
    const move = during(t, 2.2, 3.4)
    const theirs = during(t, turn + 2.2, turn + 3.6)
    const decides = during(t, 0.4, 2.3)
    stance.bow = 0.12 + move * 0.2 + theirs * 0.1 + Math.sin(time * 1.1) * 0.02
    stance.leftForward = 0.35 + move * 1.1 + decides * 0.15
    stance.leftOut = Math.sin(t * 6) * 0.12 * decides // above one square and then another
    stance.rightForward = 0.35 + thinking * (1.05 + Math.sin(time * 6.5) * 0.05) // tapping its chin on the other one's turn
    stance.rightOut = -thinking * 0.95
    // Its eyes go over the board, to the other one once it has moved, and to where that moves.
    stance.look = Math.sin(t * 2.7) * 0.2 * decides
    stance.nod = 0.1 + theirs * 0.12 - during(t, 3.2, turn + 1.4) * 0.3
    stance.cock = thinking * 0.17 - decides * 0.1
  },
  /** Over a map: following the trail on it with a flipper and looking up at the other one, and else wondering, a flipper at its chin. */
  plot(time, stance) {
    sit(stance)
    const t = time % (2 * TURNS.plot)
    const traces = upFor(t, 0.3, 3.6, 0.7)
    const shows = during(t, 3.4, TURNS.plot)
    const thinking = upFor(t, TURNS.plot + 0.6, 2 * TURNS.plot - 0.3, 0.8)
    stance.bow = 0.1 + traces * 0.24 + thinking * 0.06
    stance.leftForward = 0.35 + traces * (0.95 + Math.sin(t * 5.2) * 0.07)
    stance.leftOut = traces * (0.12 - t * 0.17)
    stance.rightForward = 0.35 + thinking * (1.05 + Math.sin(time * 5) * 0.05)
    stance.rightOut = -thinking * 0.95
    stance.look = traces * (0.25 - t * 0.12)
    stance.nod = 0.08 + traces * 0.12 - shows * 0.3
    stance.cock = thinking * 0.15 - shows * 0.12
  },
  /** On a rocking horse, both flippers on its bar, leaning back when it tips forward. */
  rock(time, stance) {
    sit(stance)
    stance.leftForward = stance.rightForward = 1.1
    stance.leftOut = stance.rightOut = 0.1
    stance.bow = 0.1 - Math.sin(time * 2.2 + 0.4) * 0.07
    stance.nod = Math.sin(time * 2.2 - 0.5) * 0.05
    stance.lids = during(time % 9, 5.5, 8) * 0.6
  },
  /** Bowing to those who listened, and looking up at them again. */
  bow(time, stance) {
    const deep = bowing(time)
    stance.bow = deep * DEEPEST_BOW
    stance.leftForward = stance.rightForward = 0.9 // round what it plays
    stance.leftOut = stance.rightOut = 0.2
  },
  /** Clapping on its seat, now faster and now slower. */
  clap(time, stance) {
    sit(stance)
    POSES.applaud(time, stance)
  },
  /** The same, standing. */
  applaud(time, stance) {
    const apart = Math.sin(time * 8 + Math.sin(time * 0.7) * 2) ** 2
    const eager = 0.8 + Math.sin(time * 1.1) * 0.2
    // One flipper claps on the other one, which gives way a little.
    stance.leftForward = 0.95
    stance.rightForward = 1.02 + apart * 0.08
    stance.leftOut = -1.03 + apart * 0.4 * eager
    stance.rightOut = -1.05 + apart * 0.95 * eager
    stance.bow = 0.06 + Math.sin(time * 1.6) * 0.04
    stance.lift += (1 - apart) * 0.007 * eager
    stance.lean = Math.sin(time * 1.3) * 0.05
    stance.nod = (1 - apart) * 0.05
    stance.cock = Math.sin(time * 0.9) * 0.1
  },
  /** A pizza chef: taking dough, kneading and tossing it, spreading sauce, and baking it in the oven behind. */
  cook(time, stance) {
    const { kneads, tosses, sauces, tops, lifts, slides, served, ends, waits, fetches } = COOKING
    const takes = during(time, 0, kneads)
    const presses = during(time, kneads, tosses)
    const spreads = during(time, sauces, tops)
    const tossed = time > tosses && time < sauces ? ((time - tosses) % TOSS) / TOSS : undefined
    const up = tossed === undefined ? 0 : during(tossed, -0.3, 0.3) + during(tossed, 0.7, 1.3)
    const { turn, reach } = baking(time)
    const holds = between(time, lifts - 0.6, lifts) - between(time, slides, ends)
    const pushes = during(time, slides, served + 0.3)
    stance.turn = turn - takes * 0.5 + pushes * 0.45
    stance.bow = 0.03 + takes * 0.12 + presses * 0.14 + spreads * 0.1 - up * 0.08 + reach * 0.2 + pushes * 0.12
    const busy = between(time, 0.5, kneads) - between(time, tops + 1.8, lifts - 0.4)
    const kneading = presses * Math.sin(time * 7) * 0.2
    stance.leftForward = stance.rightForward = Math.max(busy, holds) * 0.85 + up * 1.0 + reach * 0.4 + pushes * 0.3
    stance.leftForward += kneading
    stance.rightForward += takes * 0.5 - kneading + spreads * 0.25
    stance.leftOut = stance.rightOut = -0.2 * (busy + holds)
    stance.rightOut += spreads * Math.sin(time * 5) * 0.2
    // It looks after the dough, into the oven while that bakes, and at its guests when there is nothing to do.
    stance.nod = -up * 0.25 + presses * 0.15 + spreads * 0.15 + reach * 0.1
    stance.cock = during(time, waits, fetches) * Math.sin(time * 1.3) * 0.12
    stance.look = between(time, ends, ends + 1) * Math.sin((time - ends) * 0.8) * 0.5
  },
  /** Stirring in a pan, and tossing a pancake out of it now and then. */
  fry(time, stance) {
    const { up, swings } = frying(time)
    stance.bow = 0.16 - swings * 0.1
    stance.leftForward = 1.85 + swings * 0.1 + Math.sin(time * 5) * 0.06 * (1 - swings) // over the edge of the stove
    stance.leftOut = -0.45
    stance.rightForward = 1.82 + swings * 0.2 // at the handle
    stance.rightOut = -0.1
    stance.stretch = swings * 0.03
    stance.nod = 0.12 - Math.sin(Math.PI * up) * 0.4 // its eyes follow what flies
    stance.cock = Math.sin(time * 1.1) * 0.08
  },
  /** A barista: taking a cup, letting coffee run into it at the machine behind, and putting it on the counter. */
  brew(time, stance) {
    const { turned, pours, poured, ready, ends } = BREW
    const { turn, atMachine, atCounter, isRunning } = brewing(time)
    const holding = between(time, 0.1, 0.5) - between(time, ready, ends)
    // It bends over to where it takes the cup and puts it.
    const bends = during(time, 0, 1) + during(time, turned, pours + 0.4) + during(time, poured - 0.4, poured + 0.7)
    stance.turn = turn + during(time, 0, 1) * 0.35
    stance.bow = 0.04 + atMachine * 0.1 + bends * 0.25 + atCounter * 0.36
    stance.leftForward = stance.rightForward = holding * 1.48 + bends * 0.4 + atCounter * 0.46
    stance.leftOut = stance.rightOut = holding * -0.74
    if (isRunning) {
      stance.rightForward = 1.75 + Math.sin(time * 9) * 0.08 // at the lever
      stance.rightOut = -0.35
    }
    // It shifts from foot to foot while that runs, looks around at its guests, and is content once the cup stands there.
    const waits = between(time, pours, pours + 0.6) - between(time, poured - 0.6, poured)
    stance.lean = waits * Math.sin(time * 2.4) * 0.05
    stance.look = during(time, pours + 0.7, poured - 0.6) * 0.75
    stance.nod = (during(time, turned, pours + 0.8) + during(time, poured - 0.8, poured + 0.4)) * 0.15
    stance.cock = during(time, ready, ends + 0.6) * 0.16
    stance.stretch = during(time, ready, ends + 0.4) * 0.03
    wipe(time - BREW.ends, stance)
  },
  /** Mixing a smoothie: throwing fruit into the blender, holding on to that, filling a glass, and sliding it to a guest. */
  blend(time, stance) {
    const { whirls, pours, filled, slides, served, ends } = BLEND
    const toss = TOSSES.reduce((sum, start) => sum + during(time, start - 0.35, start + 0.45), 0)
    const holds = between(time, whirls - 0.4, whirls) - between(time, pours - 0.2, pours + 0.2)
    const fills = between(time, pours, pours + 0.4) - between(time, filled - 0.3, filled)
    const pushes = between(time, slides, served) - between(time, ends, ends + 0.5)
    stance.turn = (holds + fills * 0.5) * 0.45
    stance.leftForward = 0.25 + toss * 1.6 + holds * 1.45 + fills * 0.9
    stance.rightForward = 0.25 + holds * 1.45 + fills * 0.5 + pushes * 1.2
    stance.leftOut = stance.rightOut = -0.2 * (holds + fills + pushes)
    stance.bow = 0.03 + fills * 0.14 + pushes * 0.22 - toss * 0.06
    stance.lean = Math.sin(time * 27) * 0.03 * holds
    wipe(sinceMixed(time), stance)
  },
  /** Reading out of a newspaper to the one beside it, who then has it, while this one listens and laughs. */
  share(time, stance) {
    sit(stance)
    const t = time % (2 * TURNS.share)
    if (t < TURNS.share) {
      stance.bow = 0.12 + during(t, 2, 2.6) * 0.1 + during(t, 3.6, 4.2) * 0.1
      stance.leftForward = stance.rightForward = 0.95
      stance.leftOut = stance.rightOut = -0.15
      return
    }
    const laugh = during(t, 2 * TURNS.share - 1.8, 2 * TURNS.share)
    stance.bow = 0.08 + laugh * Math.sin(time * 12) * 0.14
    stance.lift += laugh * Math.abs(Math.sin(time * 12)) * 0.02
    stance.leftForward = stance.rightForward = 0.3 + laugh * 0.9
    stance.lean = Math.sin(time * 1.1) * 0.05
  },
  /** Explaining something to a class, with a flipper toward the board now and then. */
  lecture(time, stance) {
    const point = during(time % 7, 3.5, 6)
    stance.turn = -point * 0.7
    stance.leftForward = 0.5 + Math.sin(time * 3) * 0.4 * (1 - point)
    stance.rightOut = 0.2 + point * 1.5
    stance.bow = 0.06 + Math.sin(time * 5) * 0.03
  },
  /** Leaning toward the class, a flipper at the ear hole, and nodding. */
  ask(time, stance) {
    stance.bow = 0.16 + during(time % 2.6, 1.6, 2.3) * 0.12
    stance.rightForward = 1.9
    stance.rightOut = -0.1
    stance.lean = -0.1
  },
  /** With its back to the class, writing on the board. */
  chalk(time, stance) {
    stance.turn = Math.PI
    stance.rightForward = 1.9 + Math.sin(time * 9) * 0.12
    stance.rightOut = Math.sin(time * 1.1) * 0.35
    stance.lean = Math.sin(time * 1.1) * -0.06
  },
  /** At a desk, writing, with a look up in between. */
  write(time, stance) {
    sit(stance)
    const looking = upFor(time % 6, 4, 6, 0.6)
    const along = alongLine(time % 6, 2)
    stance.bow = 0.24 - looking * 0.2
    stance.rightForward = 0.95 + Math.sin(time * 11) * 0.06 * (1 - looking) + looking * 0.45 // to its chin
    stance.rightOut = -0.36 + along * 0.3 * (1 - looking) - looking * 0.59
    stance.leftForward = 0.8
    stance.look = (0.12 - along * 0.26) * (1 - looking) + looking * 0.3
    stance.nod = 0.08 - looking * 0.3
    stance.cock = looking * 0.14
  },
  /** At a desk with a flipper up, stretching to be seen. */
  raise(time, stance) {
    sit(stance)
    const eager = Math.sin(time * 7) * 0.12
    stance.rightForward = 2.35
    stance.rightOut = eager
    stance.stretch = 0.04 + eager * 0.2
    stance.leftForward = 0.6
  },
  /** Standing up to answer. */
  answer(time, stance) {
    stance.stretch = 0.14
    stance.leftForward = 0.5 + Math.sin(time * 3.4) * 0.35
    stance.rightForward = 0.5 - Math.sin(time * 2.9) * 0.35
    stance.bow = 0.05 + Math.sin(time * 6) * 0.03
  },
  /** Throwing a paper plane from its desk, and then looking as if nothing had happened. */
  plane(time, stance) {
    sit(stance)
    const { aim, isAway } = flying(time)
    stance.rightForward = isAway ? 0.6 : 2.3 - aim * 1.3
    stance.bow = isAway ? 0.2 : -0.12 + aim * 0.3
    stance.leftForward = 0.6
  },
  /** Shaking a flask at a bench, until it goes off and it jumps back. */
  mix(time, stance) {
    const { shake, puff } = mixing(time)
    if (puff === undefined) {
      stance.leftForward = stance.rightForward = 1.1 + shaking(time, shake) * 4
      stance.leftOut = stance.rightOut = -0.7 // the tips are at the flask
      stance.bow = 0.05
      return
    }
    const startled = during(puff, 0, 1.4)
    stance.bow = -startled * 0.3
    stance.stretch = during(puff, 0, 0.45) * 0.12
    stance.leftOut = stance.rightOut = startled * 1.3
  },
  /** Trying out a propeller on its head, which lifts it off the ground, its feet dangling. */
  propel(time, stance) {
    const inTheAir = Math.min(1, propelled(time) * 4)
    stance.leftOut = stance.rightOut = 0.3 + inTheAir * (0.7 + Math.sin(time * 9) * 0.25)
    stance.leftToes = stance.rightToes = -inTheAir * 0.5
    stance.lean = Math.sin(time * 2.7) * inTheAir * 0.07
    stance.turn = Math.sin(time * 0.9) * inTheAir * 0.6
  },
  /** On tiptoe, flippers up like claws. */
  sneak(time, stance) {
    const step = Math.sin(time * 4)
    stance.leftForward = 1.5 + step * 0.12
    stance.rightForward = 1.5 - step * 0.12
    stance.leftOut = stance.rightOut = 0.25
    stance.leftStep = step * 0.06
    stance.rightStep = -step * 0.06
    stance.leftToes = Math.max(0, step) * 0.6
    stance.rightToes = Math.max(0, -step) * 0.6
    stance.bow = 0.14
    stance.lean = step * 0.05
  },
  /** Turning around slowly to be seen from all sides, flippers out. */
  twirl(time, stance) {
    stance.turn = time * 2.6
    stance.leftOut = stance.rightOut = 0.9 + Math.sin(time * 5) * 0.1
    stance.lean = Math.sin(time * 5) * 0.06
  },
  /** Drying somebody's hair: the dryer goes to and fro in one flipper, and the other one fluffs it up. */
  style(time, stance) {
    stance.rightForward = 1.45 + Math.sin(time * 2.2) * 0.15
    stance.rightOut = drying(time)
    stance.leftForward = 1.3 + Math.sin(time * 7) * 0.18
    stance.leftOut = -0.1
    stance.lean = Math.sin(time * 1.1) * 0.08
  },
  /** Looking through a camera, now from one side and now from the other. */
  photo(time, stance) {
    stance.leftForward = stance.rightForward = 1.55
    stance.leftOut = stance.rightOut = -0.75
    stance.bow = 0.08 + during(time % 5, 2, 4) * 0.2
    stance.lean = Math.sin(time * 0.8) * 0.12
  },
  /** Exercises for a class, four of them for four seconds each: squats, bends to the side, marching, and jumping jacks. */
  aerobics(time, stance) {
    const [part, t] = [Math.floor(time / 4) % 4, time % 4]
    const beat = Math.sin(t * Math.PI)
    if (part === 0) {
      const down = Math.abs(beat)
      stance.stretch = -down * 0.12
      stance.leftForward = stance.rightForward = 0.3 + down * 1.3
    } else if (part === 1) {
      stance.lean = beat * 0.3
      stance.leftOut = 0.4 + Math.max(0, -beat) * 1.9
      stance.rightOut = 0.4 + Math.max(0, beat) * 1.9
    } else if (part === 2) {
      waddle(t, stance)
      stance.leftForward = 0.6 + Math.sin(t * FULL_TURN) * 0.8
      stance.rightForward = 0.6 - Math.sin(t * FULL_TURN) * 0.8
    } else {
      const up = Math.abs(beat)
      stance.leftOut = stance.rightOut = 0.2 + up * 1.7
      stance.stretch = up * 0.06
    }
  },
  /** On a treadmill that goes faster and faster, until it slides off on its belly, gets up, shakes its head and goes back. */
  sprint(time, stance) {
    const { steps, isOnItsFeet, isUp } = sprinting(time)
    if (isOnItsFeet) {
      waddle(steps, stance)
      stance.leftOut = stance.rightOut = 0.3 + Math.sin(steps * FULL_TURN) * 0.15
    } else if (!isUp) lie(stance)
    else stance.turn = Math.sin(time * 11) * 0.3 * during(time % SPRINT.ends, SPRINT.getsUp, SPRINT.returns)
  },
  /** Lifting a bar with weights from its chest over its head, trembling at the top. */
  press(time, stance) {
    const up = pressing(time)
    stance.leftForward = stance.rightForward = 1.25 + up * 1.05
    stance.leftOut = stance.rightOut = 0.15
    stance.lean = up > 0.95 ? Math.sin(time * 31) * 0.015 : 0
    stance.stretch = up * 0.04
    stance.bow = -0.04
  },
  /** Washing somebody's hair with both flippers. */
  shampoo(time, stance) {
    stance.leftForward = 2.05 + Math.sin(time * 9) * 0.16
    stance.rightForward = 2.05 - Math.sin(time * 9) * 0.16
    stance.leftOut = stance.rightOut = -0.15 + Math.sin(time * 4.5) * 0.1
    stance.bow = 0.38
  },
  /** Watching television, where something funny happens every 12 seconds, at which all rock with laughter, flippers flapping. */
  laugh(time, stance) {
    sit(stance)
    const fun = Math.min(1, during(time % 12, 7.5, 11.5) * 2)
    const ha = Math.sin(time * 11)
    stance.bow = 0.04 + fun * (ha * 0.2 - 0.08)
    stance.lift += fun * Math.abs(ha) * 0.03
    stance.leftForward = stance.rightForward = 0.3 + fun * (0.9 + ha * 0.6)
    stance.leftOut = stance.rightOut = 0.15 - fun * 0.35 // before the belly, clear of those beside it
    stance.lean = Math.sin(time * 1.3) * 0.03
  },
  /** Brushing a pet that sits higher up than itself. */
  groom(time, stance) {
    const stroke = stroking(time)
    stance.bow = 0.13 + stroke * 0.04
    stance.leftForward = 1.7 + stroke * 0.33
    stance.leftOut = -0.5
    stance.rightForward = 0.55 // holding it still
    stance.lean = stroke * 0.05
    stance.stretch = stroke * 0.02
    stance.cock = Math.sin(time * 0.8) * 0.12
  },
  /** Pushing a trolley. */
  cart(time, stance) {
    waddle(time * 1.7, stance)
    stance.leftForward = stance.rightForward = 1.15
    stance.bow = 0.14
  },
  /** Shoveling coal from a heap before it into the fire behind it. */
  stoke(time, stance) {
    const { push, held, swing, turn } = shoveling(time)
    stance.turn = turn
    stance.bow = 0.08 + push * 0.4 + held * 0.12 - swing * 0.22
    stance.leftForward = stance.rightForward = 0.95 + held * 0.1 + swing * 0.75
    stance.leftOut = stance.rightOut = -0.55
    stance.lift = during(swing, 0, 1.01) * 0.02
  },
  /** Mopping the floor to and fro, and leaning on the mop for a rest. */
  mop(time, stance) {
    const { out, busy, leaning, side } = mopping(time)
    const reaches = during(out, 0, 1)
    stance.turn = reaches * 0.8 + side * 1.6
    stance.bow = reaches * 0.2 + busy * 0.2 + leaning * (0.24 + Math.sin(time * 1.6) * 0.03)
    stance.leftForward = 0.4 + out * 0.85 + leaning * 0.2
    stance.rightForward = out * (0.75 + leaning * 0.6)
    stance.leftOut = reaches * 0.6 - out * 0.05 - leaning * 0.15
    stance.rightOut = -out * 0.55 - leaning * 0.15
    stance.lean = side * 0.5
  },
  /** Both flippers on the wheel of a ship, wherever that turns, and looking where it goes. */
  helm(time, stance) {
    const over = steered(time)
    stance.leftForward = 1.2 + over * 0.55
    stance.rightForward = 1.2 - over * 0.55
    stance.leftOut = -0.35 - Math.max(0, -over) * 0.29
    stance.rightOut = -0.35 - Math.max(0, over) * 0.29
    stance.bow = 0.07
    stance.look = -over * 0.5 + Math.sin(time * 0.45) * 0.35
    stance.nod = -0.08
  },
  /** Turning slowly all around with a spyglass at one eye, and looking over that now and then. */
  spyglass(time, stance) {
    const { up, turn } = spying(time)
    stance.turn = turn
    stance.leftForward = 0.75 + up * 0.95
    stance.rightForward = 0.75 + up * 0.75
    stance.leftOut = stance.rightOut = -0.3 - up * 0.12
    stance.look = (1 - up) * Math.sin(time * 1.1) * 0.4
    stance.nod = -up * 0.05
  },
  /** Digging: a push into the earth, and up and aside with a load. */
  shovel(time, stance) {
    const { push, held, aside } = shovelAt(time)
    stance.turn = aside
    stance.bow = 0.22 + push * 0.2 - held * 0.08
    stance.leftForward = stance.rightForward = 1.47 - push * 0.08 - held * 0.4 // both at the handle
    stance.leftOut = -0.9 - held * 0.1
    stance.rightOut = -1.15 - push * 0.1 - held * 0.25
  },
  /** At a winch before it, whose crank goes round at its right. */
  crank(time, stance) {
    const turn = winched(time) * WINCH.turns * FULL_TURN
    stance.turn = 0.2
    stance.bow = 0.3 + Math.sin(turn) * 0.15
    stance.rightForward = 1.74 + Math.cos(turn - 0.48) * 0.4 // with the handle all the way round
    stance.rightOut = -0.4
    stance.leftForward = 0.85
    stance.leftOut = -0.1
    stance.nod = -upFor(time, WINCH.up - 3, WINCH.lowers + 3, 1.5) * 0.35 // up at the hook
    stance.look = upFor(time, 2, WINCH.down - 1, 1.5) * 0.4
  },
  /** Standing in the light, looking up into it, with its flippers out a little for a while. */
  gaze(time, stance) {
    const up = between(time, 0.4, 2)
    const enjoys = upFor(time % 12, 4, 10, 1.6)
    stance.bow = -0.14 * up
    stance.nod = -0.42 * up
    stance.look = Math.sin(time * 0.5) * 0.22 * up
    stance.leftOut = stance.rightOut = 0.12 + enjoys * 0.6
    stance.leftForward = stance.rightForward = enjoys * 0.25
    stance.lids = during(time % 12, 6, 9.5) * 0.9
    stance.lean = Math.sin(time * 0.8) * 0.035 * up
  },
  /** Taking something out of the earth, holding it up in delight, and taking it to its belly. */
  marvel(time, stance) {
    const up = marveling(time)
    stance.bow = 0.45 * (1 - between(time, 0.3, 1)) - up * 0.08
    stance.leftForward = stance.rightForward = 1.05 + up * 1.15
    stance.leftOut = stance.rightOut = -0.42 + up * 0.1
    stance.nod = -up * 0.3
    stance.lift = Math.abs(Math.sin(time * 5)) * 0.03 * up
    stance.lean = Math.sin(time * 5) * 0.06 * up
  },
  putOn: helmeting,
  takeOff: (time, stance) => helmeting(HELMET.lasts - time, stance),
  /** So far up or down a ladder, one flipper and one foot after the other, a rung with each. */
  climb(tiles, stance) {
    const reach = Math.sin((tiles / RUNG) * Math.PI)
    stance.leftForward = 1.75 + reach * 0.45
    stance.rightForward = 1.75 - reach * 0.45
    stance.leftStep = 0.05 - reach * 0.05
    stance.rightStep = 0.05 + reach * 0.05
    stance.leftToes = Math.max(0, -reach) * 0.4
    stance.rightToes = Math.max(0, reach) * 0.4
    stance.lean = reach * 0.07
  },
  /** Before a lever, both flippers on its bar: up with it, a rest, and down again. */
  switch(time, stance) {
    const { off, on } = SWITCH
    const holds = [off, on].reduce(
      (sum, { reaches, throws, lets }) => sum + between(time, reaches, throws) - between(time, throws + 0.6, lets),
      0,
    )
    const up = leverAt(time)
    const past = 4 * up * (1 - up) // the bar comes toward it on its way
    stance.bow = holds * (0.35 - up * 0.15 - past * 0.28)
    stance.leftForward = stance.rightForward = holds * (1.15 + up * 1.03 - past * 0.36)
    stance.leftOut = stance.rightOut = holds * -0.2
    // It looks up at the lamp meanwhile.
    stance.turn = (between(time, off.lets, off.lets + 0.7) - between(time, on.reaches - 0.9, on.reaches - 0.2)) * 0.5
  },
  /** Hanging from a jet pack, flippers out to steer. */
  fly(time, stance) {
    const steers = Math.sin(time * 2.1) * 0.22
    stance.leftOut = 0.75 + steers
    stance.rightOut = 0.75 - steers
    stance.leftForward = stance.rightForward = 0.15
    stance.leftToes = -0.5 + Math.sin(time * 7) * 0.12
    stance.rightToes = -0.5 - Math.sin(time * 7) * 0.12
    stance.lean = steers * 0.25
  },
  /** Startled in its seat, flippers before its eyes. */
  gasp(time, stance) {
    sit(stance)
    stance.bow = -0.14 + Math.sin(time * 16) * 0.015
    stance.stretch = 0.05
    stance.leftForward = stance.rightForward = 1.7
    stance.leftOut = stance.rightOut = -0.75
  },
  /** A duel with cards: choosing one, slapping it down, and then falling over or cheering, with a bow at the end. */
  duel(time, stance) {
    const { t, isWinner, bow } = dueling(time)
    const slap = during(t, 1.7, 2.7)
    stance.leftForward = 1
    stance.leftOut = -0.1
    stance.rightForward = 0.35 + slap * 1.9
    stance.bow = bow
    const after = during(t, HIT, 5.1)
    if (isWinner) {
      stance.hop = after * Math.abs(Math.sin(t * 9)) * 0.07
      stance.rightOut = after * 1.6
    } else {
      stance.rightOut = after * 1.3
      stance.leftToes = stance.rightToes = after * 0.7
    }
  },
  /** Bowing before a great door, looking in once it is open, and bowing again. */
  honor(time, stance) {
    const deep = Math.max(during(time, 0.2, 2.4), during(time, HONOR.shut - 0.2, HONOR.lasts))
    const awe = during(time, HONOR.opens, HONOR.shut)
    stance.bow = deep * DEEPEST_BOW - awe * 0.1
    stance.leftForward = stance.rightForward = 0.3 + deep * 0.7
    stance.leftOut = stance.rightOut = 0.1 + awe * 0.35
    stance.look = awe * Math.sin(time * 1.1) * 0.25
  },
  /** An old master on a cushion, breathing slowly, who now and then points something out. */
  teach(time, stance) {
    sit(stance)
    const point = during(time % 11, 7, 9.5)
    stance.stretch = Math.sin(time * 1.4) * 0.02
    stance.bow = 0.06 + point * 0.05
    stance.leftForward = 0.35 + point * 1.1
    stance.rightForward = 0.35
  },
  /** Eating on its feet. */
  snack(time, stance) {
    const { up, chewing } = snacking(time)
    stance.leftForward = 0.85 + up * 0.5
    stance.leftOut = -0.45
    stance.rightForward = 0.1 + up * 0.15
    stance.bow = up * 0.07 + chewing * 0.02
    stance.nod = chewing * 0.1
    stance.lean = Math.sin(time * 0.9) * 0.03
  },
  /** Holding a stick into a fire. */
  toast(time, stance) {
    sit(stance)
    stance.bow = 0.1
    stance.leftForward = 0.95 + Math.sin(time * 1.4) * 0.08
    stance.leftOut = -0.2
  },
  read(time, stance) {
    sit(stance)
    // Its head follows the lines, and now and then something in there is funny.
    const fun = during(time % 23, 14, 16.2)
    stance.bow = 0.12 + fun * Math.sin(time * 12) * 0.05
    stance.lift += fun * Math.abs(Math.sin(time * 12)) * 0.012
    stance.look = 0.12 - alongLine(time, 1.5) * 0.24
    stance.nod = during(time % 6, 0.4, 1.6) * -0.08 + 0.05
    stance.cock = during(time % 23, 6, 11) * 0.12
    stance.leftForward = 0.85 + during(time % 6, 0, 0.7) * 0.5
    stance.rightForward = 0.85
    stance.leftOut = stance.rightOut = -0.3
  },
  /** Lying back in a deck chair. */
  recline(time, stance) {
    sit(stance)
    stance.bow = -0.62 + Math.sin(time * 1.4) * 0.02
    stance.leftOut = stance.rightOut = 0.55
  },
  /** Digging with a spade: down into the ground, and up with a load. */
  dig(time, stance) {
    const load = digging(time)
    stance.bow = 0.55 - load * 0.6
    stance.leftForward = stance.rightForward = 0.75 + load * 0.75
    stance.leftOut = stance.rightOut = -0.25
  },
  wash(time, stance) {
    stance.bow = 0.5
    stance.leftForward = 0.85 + Math.sin(time * 9) * 0.3
    stance.rightForward = 0.85 - Math.sin(time * 9) * 0.3
    stance.leftOut = stance.rightOut = -0.15
    stance.lean = Math.sin(time * 4.5) * 0.07
  },
  /** Holding something up at its side for all to see, and turning a little with it. */
  show(time, stance) {
    stance.leftOut = 1.7 // as in `lead`, in which it brings that
    stance.rightOut = 0.35 + during(time % 4, 1, 3) * 0.5
    stance.stretch = Math.abs(Math.sin(time * 3)) * 0.04
  },
  /** Bent forward with its flippers hanging: to look at what goes on below it, or because it has lost. */
  stoop(time, stance) {
    stance.bow = 0.46 + Math.sin(time * 1.3) * 0.04
    stance.turn = Math.sin(time * 1.9) * 0.16
    stance.leftForward = stance.rightForward = 0.42
    stance.leftOut = stance.rightOut = 0.12
  },
  /**
   * At a drinks machine in which a can sticks: pressing the button, pushing it, bumping it with its belly, taking the
   * can out, drinking that and throwing it away.
   */
  getCan(time, stance) {
    const { pushes, bumps, taken, thrown } = CAN
    const push = pushes.reduce((sum, start) => sum + during(time, start, start + 0.9), 0)
    const back = during(time, bumps - 0.5, bumps + 0.1)
    const bump = during(time, bumps, bumps + 0.6)
    const reach = during(time, taken - 0.7, taken + 0.6)
    const { turn, sip } = drinkingCan(time)
    const throws = during(time, thrown - 0.6, thrown + 0.4)
    stance.turn = turn
    const holds = time > taken && time < thrown ? 1 : 0
    stance.bow = push * 0.3 - back * 0.25 + bump * 0.3 + reach * 0.5 - sip * 0.16
    stance.lift = bump * 0.05
    stance.rightForward = during(time, 0.2, 1) * 1.5 + push * 1.3
    stance.leftForward = push * 1.3 + Math.max(reach * 0.6, holds * (0.8 + sip * 0.7), throws * 1.8)
    stance.leftOut = holds * -0.35 + back * 0.4
    stance.rightOut = back * 0.4
  },
  /** Taking the receiver at its left, talking into it with a flipper going, and back at the keyboard once it is down. */
  phone(time, stance) {
    sit(stance)
    const looking = during(time % 7, 5, 7)
    stance.bow = 0.14 - looking * 0.12
    tapKeys(time, stance, 1 - looking)
    const reach = during(time, CALL.picks - 0.6, CALL.talks) + during(time, CALL.hangsUp, CALL.ends + 0.4)
    const at = onThePhone(time)
    const mix = (from: number, to: number) => from + (to - from) * at
    stance.bow = mix(stance.bow, 0.05 + Math.sin(time * 5) * 0.05) + reach * 0.1
    stance.lean = at * (0.05 + Math.sin(time * 1.7) * 0.05)
    stance.look = at * -0.17 // straight on, though one flipper is up
    stance.cock = at * 0.12 // toward the receiver
    stance.leftForward = mix(stance.leftForward, 1.3)
    stance.leftOut = mix(stance.leftOut, 1.35) + reach * 0.25
    stance.rightForward = mix(stance.rightForward, 0.6 + Math.sin(time * 3) * 0.6)
    stance.rightOut = mix(stance.rightOut, 0.25 + Math.max(0, Math.sin(time * 1.3)) * 0.7)
  },
  /** Bending over to take something in both flippers, or to put it down there. */
  reach(time, stance) {
    const share = reaching(time)
    stance.bow = share * 0.4
    stance.leftForward = stance.rightForward = 1.05 + share * 0.37
    stance.leftOut = stance.rightOut = -0.42
  },
  /** At a typewriter: typing line by line, tearing the page out and reading it through, and then crumpling it up and throwing it away. */
  type(time, stance) {
    sit(stance)
    const { t, lines, along, isGood } = typing(time)
    const { torn, decides, thrown, lands } = TYPING
    tapKeys(time, stance, t < torn && lines > 0 && along < 1 ? 1 : 0)
    stance.bow = 0.12
    if (t < torn) {
      if (lines > 0 && along === 1) stance.leftOut = 0.3 // on to the next line
      stance.look = (0.5 - along) * 0.2
      stance.nod = 0.06
    } else if (t < decides) {
      const thinks = during(t, torn + 1.4, decides)
      const holds = between(t, torn + 0.1, torn + 0.6)
      stance.leftForward = 1 + holds * 0.1
      stance.rightForward = stance.leftForward + during(t, torn, torn + 0.7) * 0.9
      stance.leftOut = stance.rightOut = -0.17 - holds * 0.43
      stance.bow = 0.02
      if (isGood) stance.nod = Math.abs(Math.sin(t * 5)) * 0.25 * thinks
      else stance.look = Math.sin(t * 7) * 0.4 * thinks
    } else if (t < thrown) {
      const swings = between(t, thrown - 0.7, thrown - 0.1)
      stance.turn = -TO_BASKET * swings
      stance.leftForward = 1.56 - swings * 1.06
      stance.rightForward = 1.56 + swings * 0.74
      stance.leftOut = stance.rightOut = (-0.78 + Math.sin(t * 17) * 0.1) * (1 - swings)
    } else {
      const looks = 1 - between(t, lands + 0.5, lands + 1.2)
      stance.turn = -TO_BASKET * looks
      stance.rightForward = t < lands ? 1.2 : 0.5
      stance.leftForward = 0.5
      stance.bow = 0.1 * looks
    }
  },
  /** Telling a story from a big book: with a high voice and with a deep one in turn, creeping up on those who listen, and in the end
   * they clap. In between it reads to itself. */
  tell(time, stance) {
    sit(stance)
    const { begins, scares, ends } = STORY
    stance.bow = 0.12
    stance.leftForward = 0.85 + during(leafing(time), 0, 1) * 0.5
    stance.rightForward = 0.85
    stance.leftOut = stance.rightOut = -0.3
    if (time < begins) return void (stance.look = 0.12 - alongLine(time, 1.5) * 0.24)
    if (time >= ends) return void (stance.bow = 0.12 + during(time, ends + 0.8, ends + 3.2) * 0.35)
    if (time > scares - 2 && time < scares + 1.6) {
      const isOut = time >= scares
      stance.bow = isOut ? -0.05 : 0.36
      stance.stretch = isOut ? 0.12 : -0.06
      stance.lift += isOut ? during(time, scares, scares + 0.6) * 0.07 : 0
      stance.rightForward = isOut ? 2.2 : 1.2
      return
    }
    const isHigh = (time - begins) % (2 * VOICE) < VOICE
    if (isHigh) {
      stance.bow = -0.04
      stance.stretch = 0.07 + Math.sin(time * 11) * 0.015
      stance.rightForward = 1.75 + Math.sin(time * 9) * 0.25
      stance.lean = Math.sin(time * 3.3) * 0.08
    } else {
      stance.bow = 0.2 + Math.sin(time * 2.4) * 0.04
      stance.stretch = -0.06
      stance.rightForward = 0.7
      stance.rightOut = 0.95 + Math.sin(time * 1.8) * 0.3
      stance.turn = Math.sin(time * 1.2) * 0.25
    }
  },
  /** Under a bar that is lower in each round: leaning back farther, flippers out, with little steps. */
  limbo(time, stance) {
    const { starts, through, lasts, turns, pause } = LIMBO
    const round = lasts * turns + pause
    const t = (time % round) % lasts
    const under = between(t, starts, starts + 0.6) - between(t, through - 0.35, through)
    waddle(time * 1.8, stance)
    stance.bow = -under * (0.66 + Math.floor(time / round) * 0.18)
    stance.leftOut = stance.rightOut = 0.3 + under * 0.8 + Math.sin(time * 8) * 0.08
  },
  /** Looking round to all sides. */
  peek(time, stance) {
    stance.turn = Math.sin(time * 1.5) * 1.3
    stance.leftOut = stance.rightOut = 0.35
  },
}

import type { Cast } from "../sim/cast"
import { curtainAt, PLAY, playAt } from "../sim/play"
import { between, lightsAt } from "../sim/pose"
import { type Pieces, setLamp } from "./assets"
import { ENLARGED, openFor } from "./roomParts"

// What moves by itself in the Theater, as in blender/rooms/theater.py: its door, its curtain, what is painted on its stage and the light on that.

/** The middle of the foot of the door, from how near somebody has it wide open and from how far off it starts to open, and how far it
 * turns. Guests come and go 1.07 off, out of sight, where it has to be closed. */
const THEATER_DOOR = { x: -3.2, y: 0, z: 0.94 }
const OPENED = { near: 0.6, far: 1 }
const TURNS = 1.75
/** How much of each half of the curtain's width is left when it is open, and how much lower it is then. */
const [GATHERED, LOWER] = [0.13, 0.2]
/** What is painted for the first play and what for the next one, turn by turn. */
const SETS: readonly string[][] = [
  ["coast", "coastCloth", "sun", "sunRopes", "clouds", "wavesFar", "boat", "wavesNear"],
  ["woods", "woodsCloth", "moon"],
]
/** How deep the painted cloth on the boards is when it is drawn back under the closed curtain. */
const DRAWN_BACK = 0.73
/** The colors of the spotlights, one after another. */
const BEAMS = ["beamsWarm", "beamsBlue", "beamsRose"]
/** How far the sun sinks behind the hill while the snowman sneaks, how long its ropes are before that, and how far the lever of the lights goes, away and back. */
const [SINKS, ROPES, LEVER] = [1.4, 0.53, 0.3]

/** Has a piece be so far from where it was made. */
function shift(piece: Pieces[string], x: number, y = 0) {
  const { position, userData } = piece
  const from = (userData["from"] ??= position.clone())
  position.set(from.x + x, from.y + y, from.z)
}

/** Which color the spotlights have: one for each part of the play, and the next one while somebody at the box has the lever over. */
function beamAt(now: number, lever: number) {
  const part = now >= PLAY.dances && now < PLAY.closes ? 2 : now >= PLAY.sneaks && now < PLAY.scares ? 1 : 0
  return (part + Math.round(lever)) % BEAMS.length
}

/** Moves the pieces of its model after so many seconds, for those who are in it. */
export function moveTheater(pieces: Pieces, time: number, all: Cast["all"]) {
  pieces["roof"]!.castShadow = false // or the sets would be dark
  setLamp(1) // for the beams, which shine like the light of a lamp
  // Its hinge is toward the viewer, and it swings out of the room.
  pieces["door"]!.rotation.y = openFor(all, THEATER_DOOR, OPENED) * TURNS
  // Open, it is a little lower too, so that nobody sees it over the wall.
  const open = curtainAt(time)
  for (const name of ["curtainLeft", "curtainRight"])
    pieces[name]!.scale.set(1 - open * (1 - GATHERED), 1 - open * LOWER, 1)

  const { now, before } = playAt(time)
  // At Christmas, there is a town to play in instead.
  const set = pieces["town"] ? ["town", "townCloth", "moon"] : SETS[before % SETS.length]!
  for (const name of SETS.flat()) pieces[name]!.visible = set.includes(name)
  for (const name of set.filter((each) => each.endsWith("Cloth")))
    pieces[name]!.scale.z = DRAWN_BACK + open * (1 - DRAWN_BACK)
  // The waves go to and fro against each other, and the boat with them.
  shift(pieces["wavesNear"]!, Math.sin(time * 1.1) * 0.1)
  shift(pieces["wavesFar"]!, -Math.sin(time * 1.1) * 0.08)
  shift(pieces["boat"]!, Math.sin(time * 0.5) * 0.12, Math.abs(Math.sin(time * 1.1)) * 0.03)
  pieces["boat"]!.rotation.z = Math.sin(time * 1.1 + 1) * 0.05
  const night = between(now, PLAY.sneaks, PLAY.sneaks + 4) - between(now, PLAY.scares + 1, PLAY.dances)
  shift(pieces["sun"]!, 0, -night * SINKS)
  pieces["sunRopes"]!.scale.y = 1 + (night * SINKS) / (ROPES * ENLARGED)

  const lights = all.find(({ rest, outing }) => rest && outing!.hangout.key.startsWith("lights "))?.rest!.time ?? 0
  const lever = lightsAt(lights)
  pieces["lever"]!.rotation.x = lever * 2 * LEVER - LEVER
  const lit = open > 0.5 ? BEAMS[beamAt(now, lever)] : undefined
  for (const name of BEAMS) {
    pieces[name]!.visible = name === lit
    pieces[name]!.castShadow = false
  }
}

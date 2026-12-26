import * as THREE from "three"
import type { Cast } from "../sim/cast"
import { swingAt } from "../sim/hammocks"
import { between } from "../sim/pose"
import type { Pieces } from "./assets"

// What moves by itself in the Surf Shop, as in blender/rooms/surfShop.py: the hammocks, a mobile of shells, and the sea outside.

/** How far each hammock is turned. */
const HAMMOCKS = [80, 100].map((turn) => (turn * Math.PI) / 180)
/** How much shallower one hangs when it is empty, how far the wind moves it then, and how long it takes to sag. */
const EMPTY = { sags: 0.86, sways: 0.04, takes: 0.7 }
/** How long a wave takes to roll in, and how far, and how much the sea falls on the way, enlarged. */
const WAVE = { lasts: 11, from: -2, to: 0.12, falls: 0.24 }

/** Moves the pieces of its model after so many seconds, for those who are in it. */
export function moveSurfShop(pieces: Pieces, time: number, all: Cast["all"]) {
  for (const [k, turn] of HAMMOCKS.entries()) {
    const piece = pieces[`hammock${k + 1}`]!
    const guest = all.find(
      ({ rest, outing, toX, toZ }) =>
        rest &&
        outing!.hangout.key.startsWith("hammock ") &&
        Math.hypot(toX - piece.position.x, toZ - piece.position.z) < 0.7,
    )?.rest
    const now = piece.userData as { full?: number; time?: number }
    const step = Math.max(0, time - (now.time ?? time)) / EMPTY.takes
    // It doesn't sag slowly when the room is opened, nor when it is opened again and its clock starts anew.
    const full = time > (now.time ?? time) ? now.full! : Number(guest !== undefined)
    now.full = THREE.MathUtils.clamp(Number(guest !== undefined), full - step, full + step)
    now.time = time
    const wind = (1 - now.full) * EMPTY.sways * Math.sin(time * 1.1 + k * 2)
    // It lies with its feet toward the far end, so its left is on the other side.
    const angle = (guest ? swingAt(guest.time, guest.seconds) : 0) + wind
    piece.quaternion.setFromAxisAngle(new THREE.Vector3(Math.cos(turn), 0, -Math.sin(turn)), angle)
    piece.scale.y = EMPTY.sags + (1 - EMPTY.sags) * THREE.MathUtils.smoothstep(now.full, 0, 1)
  }
  const mobile = pieces["mobile"]!
  mobile.rotation.set(Math.sin(time * 0.9) * 0.05, Math.sin(time * 0.35) * 1.2, Math.sin(time * 1.13) * 0.05)
  for (const k of [0, 1]) {
    const wave = pieces[`wave${k + 1}`]!
    const at = (wave.userData["at"] ??= wave.position.clone()) as THREE.Vector3
    const share = (time / WAVE.lasts + 0.35 + k / 2) % 1
    const [far, high] = [WAVE.from + (WAVE.to - WAVE.from) * share, between(share, 0, 0.45) - between(share, 0.86, 1)]
    wave.position.set(at.x + (k - 0.5) * 0.3, at.y + (1 - share) * WAVE.falls, at.z + far)
    wave.scale.set(1, Math.max(0.01, high), 0.5 + 0.5 * share)
  }
}

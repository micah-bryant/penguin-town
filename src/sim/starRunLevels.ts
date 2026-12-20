import type { Box } from "./arcade"

/** Goes from one x to another and back. */
export interface Target {
  y: number
  from: number
  to: number
  /** Units per second. */
  speed: number
}

export interface Wall extends Box {
  /** Goes away once the switch is hit. */
  isGate?: true
}

interface Level {
  shots: number
  targets: Target[]
  walls?: Wall[]
  switch?: { x: number; y: number }
}

/** The levels of Star Run, on a screen of 100 by 120 with the ship at the bottom. */
export const STAR_RUN_LEVELS: readonly Level[] = [
  { shots: 4, targets: [{ y: 40, from: 20, to: 80, speed: 20 }] },
  {
    shots: 5,
    targets: [
      { y: 30, from: 10, to: 90, speed: 30 },
      { y: 60, from: 30, to: 70, speed: 20 },
    ],
  },
  {
    shots: 5,
    targets: [
      { y: 25, from: 15, to: 85, speed: 25 },
      { y: 45, from: 85, to: 15, speed: 25 },
    ],
    walls: [{ x: 50, y: 70, width: 40, height: 5 }],
  },
  {
    shots: 5,
    targets: [
      { y: 20, from: 10, to: 90, speed: 40 },
      { y: 40, from: 50, to: 50, speed: 0 },
      { y: 60, from: 20, to: 80, speed: 30 },
    ],
  },
  {
    shots: 5,
    targets: [
      { y: 25, from: 35, to: 65, speed: 15 },
      { y: 50, from: 10, to: 90, speed: 35 },
    ],
    walls: [{ x: 50, y: 37, width: 46, height: 5, isGate: true }],
    switch: { x: 12, y: 30 },
  },
  {
    shots: 6,
    targets: [
      { y: 20, from: 10, to: 45, speed: 25 },
      { y: 20, from: 90, to: 55, speed: 25 },
      { y: 55, from: 10, to: 90, speed: 45 },
    ],
    walls: [
      { x: 28, y: 75, width: 14, height: 5 },
      { x: 72, y: 75, width: 14, height: 5 },
    ],
  },
  {
    shots: 6,
    targets: [
      { y: 18, from: 20, to: 80, speed: 30 },
      { y: 34, from: 80, to: 20, speed: 30 },
      { y: 50, from: 20, to: 80, speed: 30 },
      { y: 66, from: 80, to: 20, speed: 30 },
    ],
  },
  {
    shots: 5,
    targets: [
      { y: 22, from: 25, to: 25, speed: 0 },
      { y: 22, from: 75, to: 75, speed: 0 },
      { y: 48, from: 10, to: 90, speed: 50 },
    ],
    walls: [
      { x: 25, y: 34, width: 20, height: 5, isGate: true },
      { x: 75, y: 34, width: 20, height: 5, isGate: true },
    ],
    switch: { x: 50, y: 14 },
  },
  {
    shots: 5,
    targets: [
      { y: 16, from: 10, to: 90, speed: 55 },
      { y: 32, from: 90, to: 10, speed: 45 },
      { y: 48, from: 10, to: 90, speed: 35 },
    ],
    walls: [
      { x: 20, y: 72, width: 24, height: 5 },
      { x: 80, y: 72, width: 24, height: 5 },
    ],
  },
  {
    shots: 6,
    targets: [
      { y: 16, from: 40, to: 60, speed: 15 },
      { y: 36, from: 10, to: 90, speed: 50 },
      { y: 52, from: 90, to: 10, speed: 60 },
      { y: 68, from: 10, to: 90, speed: 40 },
    ],
    walls: [{ x: 50, y: 26, width: 40, height: 5, isGate: true }],
    switch: { x: 90, y: 20 },
  },
]

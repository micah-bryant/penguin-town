import { type ArcadeGame, type Box, type Key, touches } from "./arcade"
import { STAR_RUN_LEVELS, type Target, type Wall } from "./starRunLevels"

export const WIDTH = 100
export const HEIGHT = 120

const START_LIVES = 3
/** Units per second. */
const SPEED = { ship: 55, shot: 120 }
/** Seconds between two shots. */
const RELOAD = 0.3
const PER_TARGET = 20
const PER_SHOT_LEFT = 10

interface MovingTarget extends Box, Target {
  isHit: boolean
}

/** Hit every moving target with only a few shots. Targets that were hit stay, and are in the way of the rest. */
export class StarRun implements ArcadeGame {
  readonly ship: Box = { x: WIDTH / 2, y: HEIGHT - 7, width: 9, height: 7 }
  #targets: MovingTarget[] = []
  #walls: Wall[] = []
  #switch: Box | undefined
  #shots: Box[] = []
  #shotsLeft = 0
  #levelIndex = 0
  #lives = START_LIVES
  #score = 0
  #scoreBefore = 0
  #time = 0
  #reload = 0
  #hasWon = false

  constructor(level = 1) {
    this.#levelIndex = level - 1
    this.#start()
  }

  get targets(): readonly MovingTarget[] {
    return this.#targets
  }
  get walls(): readonly Wall[] {
    return this.#walls
  }
  /** Opens the gates. Gone once it was hit. */
  get switch() {
    return this.#switch
  }
  get shots(): readonly Box[] {
    return this.#shots
  }
  get shotsLeft() {
    return this.#shotsLeft
  }
  get lives() {
    return this.#lives
  }
  get level() {
    return this.#levelIndex + 1
  }
  get score() {
    return this.#score
  }
  get hasWon() {
    return this.#hasWon
  }
  get isOver() {
    return this.#hasWon || this.#lives === 0
  }

  press(key: Key) {
    if (key !== "fire" || this.isOver || this.#shotsLeft === 0 || this.#reload > 0) return
    this.#shots.push({ x: this.ship.x, y: this.ship.y - 5, width: 1.5, height: 4 })
    this.#shotsLeft--
    this.#reload = RELOAD
  }

  advance(seconds: number, held: ReadonlySet<Key>) {
    if (this.isOver) return
    const way = Number(held.has("right")) - Number(held.has("left"))
    const margin = this.ship.width / 2
    this.ship.x = Math.max(margin, Math.min(WIDTH - margin, this.ship.x + way * SPEED.ship * seconds))
    this.#reload = Math.max(0, this.#reload - seconds)
    this.#time += seconds
    this.#moveTargets()
    for (const shot of this.#shots) shot.y -= SPEED.shot * seconds
    this.#shots = this.#shots.filter((shot) => shot.y > 0 && !this.#isStopped(shot))
    if (this.#targets.every(({ isHit }) => isHit)) this.#finish()
    else if (this.#shotsLeft === 0 && this.#shots.length === 0) {
      this.#lives--
      this.#score = this.#scoreBefore // only the try that clears the level counts
      if (this.#lives > 0) this.#start()
    }
  }

  #start() {
    const { targets, walls = [], shots, switch: lever } = STAR_RUN_LEVELS[this.#levelIndex]!
    this.#targets = targets.map(({ y, from, to, speed }) => {
      return { x: from, y, from, to, speed, width: 11, height: 5, isHit: false }
    })
    this.#walls = [...walls]
    this.#switch = lever && { ...lever, width: 7, height: 7 }
    this.#shots = []
    this.#shotsLeft = shots
    this.#time = 0
  }

  #moveTargets() {
    for (const target of this.#targets) {
      const length = Math.abs(target.to - target.from)
      if (length === 0) continue
      const gone = (this.#time * target.speed) % (2 * length)
      target.x = target.from + Math.sign(target.to - target.from) * (gone < length ? gone : 2 * length - gone)
    }
  }

  /** Whether something is in the way of a shot. If so, it counts as hit. */
  #isStopped(shot: Box): boolean {
    const target = this.#targets.find((each) => touches(each, shot))
    if (target) {
      if (!target.isHit) this.#score += PER_TARGET
      target.isHit = true
      return true
    }
    if (this.#switch && touches(this.#switch, shot)) {
      this.#switch = undefined
      this.#walls = this.#walls.filter(({ isGate }) => !isGate)
      return true
    }
    return this.#walls.some((wall) => touches(wall, shot))
  }

  #finish() {
    this.#score += this.#shotsLeft * PER_SHOT_LEFT
    this.#scoreBefore = this.#score
    if (this.#levelIndex + 1 === STAR_RUN_LEVELS.length) {
      this.#hasWon = true
      return
    }
    this.#levelIndex++
    this.#start()
  }
}

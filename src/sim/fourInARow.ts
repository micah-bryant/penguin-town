import { currentStep, type Walker } from "./cast"
import { MEETINGS } from "./company"
import type { Disc } from "./plan"
import { TURNS } from "./pose"

// Four in a row at the tables of the Ski Lodge and the Attic: two who `ponder` there drop discs in turn until whoever began has won.

/** How many columns and rows a board has. */
export const BOARD = { columns: 5, rows: 4 }
/** Into which columns the two drop their discs, in turn. Whoever begins has four in a row with the last one. */
export const GAMES_PLAYED = [
  [1, 4, 2, 2, 4, 1, 3, 3, 0],
  [3, 1, 3, 0, 2, 2, 3, 4, 3],
]
/** When in a game the first disc is let go of, as in the pose, how long one takes to the board, and how long it then falls. */
const [FIRST, REACHES, FALLS] = [2.3, 0.5, 0.45]
/** When the winner celebrates, and when the board is emptied for the next two, in seconds. */
export const WON = FIRST + 8 * TURNS.ponder + REACHES + FALLS + 0.2
const EMPTIED = MEETINGS.ponder!.both!.seconds - 1.2

const clamp = (share: number) => Math.min(1, Math.max(0, share))

/** The discs of whoever begins, or else of the other one, so long after the start of a game, seen from the left. */
export function discsAt(columns: readonly number[], since: number, isFirst: boolean): Disc[] {
  return columns.flatMap((column, i) => {
    const t = since - FIRST - i * TURNS.ponder
    if (t < 0 || (i % 2 === 0) !== isFirst) return []
    const row = columns.slice(0, i).filter((each) => each === column).length
    const fallen = clamp((t - REACHES) / FALLS) ** 2
    // In the end all of them slide down into the foot of the board.
    const up = BOARD.rows + (row - BOARD.rows) * fallen - Math.max(0, since - EMPTIED) * 5
    return up < -0.5 ? [] : [{ column, up, reached: clamp(t / REACHES) }]
  })
}

const stayOf = (walker?: Walker) => (walker?.rest ? currentStep(walker)?.stay : undefined)

/** Shows how far each game is, and has the winner celebrate and the other one clap. */
export function playFourInARow(clock: number, all: readonly Walker[]) {
  for (const walker of all) {
    const stay = stayOf(walker)
    if (stay?.pose !== "ponder") continue
    const other = all.find(({ outing }) => outing!.hangout.key === stay.company?.[0])
    const theirs = stayOf(other)
    stay.discs = undefined
    if (theirs?.offset === undefined || stay.offset === undefined || walker.rest!.pose === "sit") continue
    const isFirst = stay.offset > theirs.offset
    const start = Math.max(stay.offset, theirs.offset)
    const since = clock - start
    const columns = GAMES_PLAYED[Math.floor(Math.abs(start)) % GAMES_PLAYED.length]!
    const isFromLeft = Math.sin(stay.heading) > 0
    stay.color = isFirst ? 0xd9382c : 0x2f4f9a
    stay.discs = discsAt(columns, since, isFirst)
    if (!isFromLeft) for (const disc of stay.discs) disc.column = BOARD.columns - 1 - disc.column
    if (since > WON) walker.rest!.pose = since > EMPTIED ? "sit" : isFirst ? "rejoice" : "clap"
  }
}

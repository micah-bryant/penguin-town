import type { Stay } from "./plan"
import { DRESSING, HOOPS, type Pose, RACE, STOKING, TURNS } from "./pose"

/** How something is done that takes two or more. */
interface Meeting {
  /** The chance in each second that somebody who is free is called to whoever is alone, 1 for at once. */
  calls: number
  /** For two who wait for each other. */
  both?: {
    /** How long they stay, once both are there. */
    seconds: number
    /** By how many seconds one is ahead of the other, for things done in turns. */
    ahead: number
    /** How the first one waits, and for how many seconds: while the other one is on its way, and while nobody is. */
    alone: Pose
    waits: { coming: number; nobody: number }
  }
}

const FOR_A_WHILE = { coming: 60, nobody: 30 }

const GAME = { seconds: 28, ahead: 0, waits: { coming: 60, nobody: 25 } }

const AT_THE_BOILER: Meeting = {
  calls: 0.3,
  both: { seconds: STOKING.rounds * STOKING.round, ahead: 0, alone: "stand", waits: FOR_A_WHILE },
}

/** Everything that takes two or more, on the island and in rooms, by what they do. These are plain numbers, tuned by eye. */
export const MEETINGS: Partial<Record<Pose | "tour", Meeting>> = {
  chat: { calls: 0.05, both: { seconds: 16, ahead: TURNS.chat, alone: "stand", waits: FOR_A_WHILE } },
  ponder: { calls: 0.05, both: { seconds: 40, ahead: TURNS.ponder, alone: "sit", waits: { coming: 60, nobody: 40 } } },
  fit: { calls: 0.05, both: { seconds: 30, ahead: TURNS.fit, alone: "stand", waits: FOR_A_WHILE } },
  share: { calls: 0.05, both: { seconds: 30, ahead: TURNS.share, alone: "sit", waits: FOR_A_WHILE } },
  plot: { calls: 0.1, both: { seconds: 40, ahead: TURNS.plot, alone: "sit", waits: { coming: 60, nobody: 40 } } },
  // Marshmallows by the fire, one of which is brown while the other is still white.
  toast: { calls: 0.2, both: { seconds: 36, ahead: 6, alone: "sit", waits: FOR_A_WHILE } },
  duel: { calls: 0.1, both: { seconds: 30, ahead: TURNS.duel, alone: "stand", waits: FOR_A_WHILE } },
  hoops: {
    calls: 0.3,
    both: { seconds: HOOPS.turns * HOOPS.lasts, ahead: TURNS.hoops, alone: "stand", waits: FOR_A_WHILE },
  },
  dress: {
    calls: 0.3,
    both: { seconds: DRESSING.turns * DRESSING.lasts, ahead: TURNS.dress, alone: "stand", waits: FOR_A_WHILE },
  },
  race: { calls: 0.1, both: { seconds: RACE.lasts, ahead: TURNS.race, alone: "pedal", waits: FOR_A_WHILE } },
  // The boiler, with one at the coal and one at the gauge and the valve: see boilerRoom.ts.
  stoke: AT_THE_BOILER,
  peek: AT_THE_BOILER,
  // A snowball fight, for which somebody may have to come up a mountain.
  throw: { calls: 1, both: { seconds: 24, ahead: TURNS.throw, alone: "wave", waits: { coming: 75, nobody: 8 } } },
  // A game at an arcade machine, which goes on alone too, and whoever cheers at it.
  play: { calls: 0.05, both: { ...GAME, alone: "play" } },
  talk: { calls: 1, both: { ...GAME, alone: "stand" } },
  volley: { calls: 1 },
  // A story, for which some gather on the floor: see story.ts.
  tell: { calls: 0.15 },
  // At a sandcastle, one with a spade and one who pats it into shape.
  dig: { calls: 0.3, both: { seconds: 26, ahead: 0, alone: "dig", waits: FOR_A_WHILE } },
  decorate: { calls: 0.3, both: { seconds: 26, ahead: 0, alone: "decorate", waits: FOR_A_WHILE } },
  // One of those who go under the bar: see Limbo.
  limbo: { calls: 0.3 },
  // The boat, which leaves with somebody at the wheel and somebody on the tube: see Crew.
  steer: { calls: 1 },
  tow: { calls: 1 },
  // The guided tour, for which a guide and some guests gather: see Tour.
  tour: { calls: 0.3 },
}

/** What takes others at this stay, if anything. */
export const meetingAt = (stay: Stay | undefined): Meeting | undefined =>
  stay?.company && MEETINGS[stay.tour ? "tour" : stay.pose]

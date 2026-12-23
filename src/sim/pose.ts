/** What a penguin's body is doing. `src/render/poses.ts` turns each one into movement. */
export type Pose =
  | "stand"
  | "walk"
  | "sit"
  | "wave"
  | "dance"
  | "throw"
  | "chat"
  | "ponder"
  | "bow"
  | "clap"
  | "applaud"
  | "cook"
  | "duel"
  | "brew"
  | "blend"
  | "share"
  | "lecture"
  | "ask"
  | "chalk"
  | "write"
  | "raise"
  | "answer"
  | "plane"
  | "mix"
  | "propel"
  | "sneak"
  | "gasp"
  | "twirl"
  | "style"
  | "photo"
  | "aerobics"
  | "sprint"
  | "press"
  | "wash"
  | "teach"
  | "drill"
  | "eat"
  | "drink"
  | "munch"
  | "fit"
  | "doze"
  | "pet"
  | "play"
  | "strum"
  | "blow"
  | "shake"
  | "sway"
  | "swing"
  | "pedal"
  | "board"
  // Out on the snow, in the sea and at what stands about.
  | "belly"
  | "swim"
  | "shiver"
  | "angel"
  | "nap"
  | "push"
  | "lift"
  | "decorate"
  | "fish"
  | "balance"
  | "hop"
  | "rejoice"
  | "volley"
  | "cheer"
  | "talk"
  | "guide"
  | "lead"
  | "snack"
  | "toast"
  | "read"
  | "recline"
  | "dig"
  | "shampoo"
  | "laugh"
  | "cart"
  | "carry"
  | "hold"
  | "groom"
  | "peek"
  | "stoop"
  | "getCan"
  | "steer"
  | "tow"
  // In the hockey match.
  | "hockey"
  | "shoot"
  | "celebrate"

/** Seconds between one penguin's hits of the ball in a volleyball rally. The other one hits it halfway between. */
export const RALLY = 2.6

/** How often a snowball is thrown, and how long after it began to be picked up it lands, in seconds. */
export const THROW = { every: 3, lands: 1.6 }

/**
 * A can that sticks in the drinks machine, in seconds: when somebody pushes the machine twice, bumps it, when the can
 * drops, when it is taken out, thrown into the bin once empty, and lands there.
 */
export const CAN = { pushes: [1.2, 2.3], bumps: 3.6, drops: 4.1, taken: 5.2, thrown: 12.9, gone: 13.5 }

/** How long a round of a card duel lasts, in seconds, and how many of them the two play before they swap hands. */
export const DUEL = { round: 6, rounds: 5 }

/** Making a coffee, in seconds: when the barista has turned to the machine, when coffee runs into the cup and no longer does,
 * when the barista is back at the counter, when the cup stands there, and when the next one can be made. */
export const BREW = { turned: 1.7, pours: 2.4, poured: 5.4, back: 6.6, ready: 7.2, ends: 7.8 }
/** Mixing a smoothie, in seconds: when the fruit is in and the blender starts, when it runs out into the glass, when that is
 * full, when it starts to slide over to a guest and has done so, and when the next one can be mixed. */
export const BLEND = { whirls: 3.9, pours: 7, filled: 9, slides: 16, served: 17.2, ends: 17.7 }

/** Wiping a counter while there is nothing else to do, in seconds: how often that begins, and when it starts and ends. */
export const WIPE = { every: 7, from: 2, to: 6 }

/** How long one of two takes before it is the other one's turn, in seconds: to speak, to move, to try on a hat, to throw, to strike, to have
 * the other hand of cards, and to read from the newspaper. */
export const TURNS = { chat: 3.2, ponder: 4, fit: 5, throw: 1.9, swing: 0.45, duel: DUEL.round * DUEL.rounds, share: 5 }

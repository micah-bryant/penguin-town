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
  | "cook"
  | "duel"
  | "teach"
  | "drill"
  | "eat"
  | "drink"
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
  | "snack"
  | "toast"
  | "read"
  | "recline"
  | "dig"
  | "wash"
  | "peek"
  | "steer"
  | "tow"
  // In the hockey match.
  | "hockey"
  | "shoot"
  | "celebrate"

/** Seconds between one penguin's hits of the ball in a volleyball rally. The other one hits it halfway between. */
export const RALLY = 2.6

/** How long a round of a card duel lasts, in seconds, and how many of them the two play before they swap hands. */
export const DUEL = { round: 6, rounds: 5 }

/** How long one of two takes before it is the other one's turn, in seconds: to speak, to move, to strike, and to have the other hand of cards. */
export const TURNS = { chat: 3.2, ponder: 4, swing: 0.45, duel: DUEL.round * DUEL.rounds }

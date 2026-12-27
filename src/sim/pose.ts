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
  | "fry"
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
  | "piano"
  | "dim"
  | "strum"
  | "blow"
  | "shake"
  | "sway"
  | "swing"
  | "pedal"
  | "race"
  | "hoops"
  | "dress"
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
  | "bring"
  | "keep"
  | "groom"
  | "peek"
  | "show"
  | "stoop"
  | "getCan"
  | "phone"
  | "reach"
  | "type"
  | "tell"
  | "limbo"
  | "honor"
  | "steer"
  | "stoke"
  | "mop"
  | "climb"
  | "fly"
  | "switch"
  | "tow"
  // In the Attic.
  | "rock"
  | "plot"
  // In the Cave Mine.
  | "shovel"
  | "crank"
  | "gaze"
  | "marvel"
  | "putOn"
  | "takeOff"
  // On the Pirate Ship.
  | "helm"
  | "spyglass"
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

/** Before one of the great doors of the Dojo, in seconds: how long somebody is there, and when the door opens, has shut again, and how
 * long either takes. */
export const HONOR = { lasts: 11, opens: 2, shut: 9.2, takes: 1.5 }

/** How long a round of a card duel lasts, in seconds, and how many of them the two play before they swap hands. */
export const DUEL = { round: 6, rounds: 5 }

/** A surfing lesson, in seconds: when those who have listened paddle, jump up, ride, start to wobble, when one of them falls off,
 * lies in the sand, gets up and shakes that off, climbs back on and is there, and when the next lesson begins. */
export const SURFING = {
  paddles: 5,
  jumps: 11,
  rides: 11.7,
  wobbles: 15,
  falls: 18.5,
  lies: 19.1,
  shakes: 21.6,
  climbs: 23.4,
  back: 24,
  ends: 25.5,
}
/** Limbo, in seconds: when whoever's turn it is stands before the bar, is through, and is back in line on the other side, and
 * how long a turn lasts. After three `turns` there is a `pause`, in which the bar goes lower, and after four `rounds` it goes
 * up again. Whoever knocks it down `hits` it, bends down for it, and `lifts` it back up before it gets in line. */
export const LIMBO = {
  starts: 0.8,
  through: 3.3,
  back: 4.1,
  lasts: 4.5,
  turns: 3,
  pause: 1.8,
  rounds: 4,
  hits: 2.2,
  bends: 2.8,
  lifts: 3.6,
  lifted: 4.6,
}

/** Making a coffee, in seconds: when the barista has turned to the machine, when coffee runs into the cup and no longer does,
 * when the barista is back at the counter, when the cup stands there, and when the next one can be made. */
export const BREW = { turned: 1.7, pours: 2.4, poured: 5.4, back: 6.6, ready: 7.2, ends: 7.8 }
/** Making a pizza, in seconds: when the dough is out of its bowl, when it is flat and tossed for the first of three times, when sauce goes
 * on it, and then cheese, when the peel is lifted with it, before the oven, in there, and out again without it, when the peel goes in
 * for the pizza, has it, is out and back over the counter, when the pizza slides off it and lies there, and when the next one can be
 * made. */
export const COOKING = {
  kneads: 1.4,
  tosses: 3.4,
  sauces: 9.4,
  tops: 13.4,
  lifts: 16,
  turned: 17.4,
  bakes: 18.4,
  waits: 19.4,
  fetches: 24.4,
  has: 25.4,
  out: 26.4,
  back: 27.8,
  slides: 28.4,
  served: 29.6,
  ends: 30.4,
}
/** Where the pizzas that are ready lie on the counter, seen from the cook: how far to its left and ahead, and how high up, in tiles. */
export const READY = [
  { side: 0.635, ahead: 0.295, up: 0.3 },
  { side: 0.32, ahead: 0.52, up: 0.3 },
] as const
/** Mixing a smoothie, in seconds: when the fruit is in and the blender starts, when it runs out into the glass, when that is
 * full, when it starts to slide over to a guest and has done so, and when the next one can be mixed. */
export const BLEND = { whirls: 3.9, pours: 7, filled: 9, slides: 16, served: 17.2, ends: 17.7 }

/** Wiping a counter while there is nothing else to do, in seconds: how often that begins, and when it starts and ends. */
export const WIPE = { every: 7, from: 2, to: 6 }

/** A telephone call, in seconds: when whoever is called reaches for the receiver, has it at its ear, puts it down again and lets
 * go of it. At the reception that is followed by writing down what was said. */
export const CALL = { picks: 1.5, talks: 2.2, hangsUp: 9, ends: 9.8, written: 14 }

/** A turn at the basketball hoop, in seconds: when the first ball is picked up, when it is dribbled, raised and thrown, when it
 * is at the hoop, when the other one has it, and how long all that takes; and how many turns make a game. */
export const HOOPS = {
  picks: 0.4,
  dribbles: 0.9,
  raises: 1.9,
  throws: 2.5,
  hits: 3.85,
  caught: 5.95,
  lasts: 6.2,
  turns: 6,
}
/** A turn at the fitting rooms, in seconds: when one goes and is behind the curtain, when it comes out and is back, when it has
 * turned around, and how long all that takes with what the other one thinks of it; and how many turns there are. */
export const DRESSING = { goes: 0.4, gone: 1.5, comes: 3.1, back: 4.2, turned: 5.8, lasts: 7.6, turns: 4 }
/** Looking into a chest, in seconds: when its lid starts to open and is open, when it starts to close and is closed, and when that is over. */
export const LID = { opens: 0.3, open: 1.2, closes: 6.6, closed: 7.4, lasts: 7.8 }
/** Reaching out for something or to put it down, in seconds: when it is there, and when that is over. */
export const REACH = { there: 0.8, ends: 1.6 }
/** A helmet from the trough of the Cave Mine, in seconds: when it is taken out, when it is on, and when that is over. */
export const HELMET = { takes: 0.6, there: 1.4, lasts: 2 }
/** Digging with a shovel, in seconds: when it is in the earth, up with a load and turned aside, when that falls off, when the shovel is
 * back, how long all that takes, and how many times it is done. */
export const SHOVELING = { pushed: 0.6, lifted: 1.2, aside: 1.7, drops: 1.75, back: 2.5, load: 2.6, loads: 12 }
/** At the winch, in seconds: when the hook starts to go up and is there, when it starts to go down and is there, and when that is over;
 * and how many times the crank goes round for each way. */
export const WINCH = { starts: 1, up: 10, lowers: 14, down: 23, lasts: 24, turns: 7 }
/** How far up the hook is, 0 to 1, for whoever has been at the winch for so long. */
export const winched = (time: number) => between(time, WINCH.starts, WINCH.up) - between(time, WINCH.lowers, WINCH.down)
/** Typing a page, in seconds: how long a line takes and how many there are, when the page is torn out and read through, when it is
 * crumpled up, thrown and in the basket, and when the next one begins. Every other one is good, and taken to the press at `decides`. */
export const TYPING = { line: 1.9, lines: 8, torn: 16, decides: 19.6, thrown: 21.6, lands: 22.3, ends: 24.5 }
/** Telling a story, in seconds: for how long whoever does so reads to itself between two of them, when all are startled, when they
 * clap, and when that is over. */
export const STORY = { begins: 6, scares: 34, ends: 43, over: 49 }

/** A race on two bikes, in seconds: how long they pedal, and how long all of it takes. One is so far `ahead`, and wins. */
export const RACE = { ends: 19, lasts: 25, ahead: 30 }

/** Stoking a boiler, in seconds. A load of coal: when the shovel is in the heap, up with the load and before the fire, when that
 * flies and lands in there, and when the shovel is back at the heap, stands in it, and the next one can begin. A round for two: so
 * many loads, when the other one waves because it is too hot, turns the valve, steam comes out, all has cooled down, and the first
 * one claps. Whoever is alone throws in a load `every` so often. */
export const STOKING = {
  pushed: 0.5,
  lifted: 0.9,
  aims: 1.4,
  throws: 1.5,
  lands: 1.9,
  back: 2.4,
  stands: 2.8,
  load: 3,
  loads: 4,
  waves: 12,
  waved: 13.6,
  turns: 14,
  hisses: 15,
  turned: 19,
  cooled: 20,
  claps: 20.2,
  ends: 23,
  round: 24,
  rounds: 2,
  every: 12,
}
/** Mopping a puddle, in seconds: how long it takes to get the mop out of its bucket or put it back, to mop, and to lean on the mop
 * meanwhile, how many times, and how long all that takes. */
export const MOPPING = { takes: 1, mops: 6, leans: 4, times: 2, lasts: 22 }
/** At the wheel of a ship, in seconds: when it starts to go over to one side and is there, the same to the other side and back to the middle,
 * and how long all that takes; and how far the wheel goes, in radians. */
export const HELM = { over: [5, 7.5], other: [17, 21], back: [31, 33.5], lasts: 41, turns: 0.45 } as const
/** How far the wheel has gone over after so many seconds: up on the left of whoever steers above 0. It gives a little on the waves. */
export function steered(time: number) {
  const { over, other, back, lasts, turns } = HELM
  const t = time % lasts
  const side = between(t, ...over) - 2 * between(t, ...other) + between(t, ...back)
  return side * turns + Math.sin(time * 0.9) * 0.05
}
/** Looking out through a spyglass, in seconds: when it is up at the eye, when it goes down for a while and is up again, how long one round
 * of that takes, when it is put away, and how long all of it takes. */
export const SPYING = { up: 1.6, down: 12, again: 17, round: 17, away: 50, lasts: 51.5 }
/** Looking for an old paper in a drawer, in seconds: when that starts to open and is open, when a paper is found and out, when the
 * drawer starts to close and is closed, and how long all that takes. */
export const RUMMAGE = { opens: 0.4, open: 1.1, finds: 5.5, out: 6.1, closes: 6.4, closed: 7.1, lasts: 7.4 }
/** A flight with a jet pack, in seconds: when that is on, when one walks out onto the pad and is there, when that starts to tip up and
 * has, when the flames start, when it lifts off, is up and goes round the tower, when the pad is level again, when it is over that and
 * down, when it walks back and is there, when the pack hangs in its place again, and how long all that takes. */
export const FLIGHT = {
  worn: 1.2,
  goes: 2,
  there: 3.4,
  tips: 3.9,
  tipped: 5.4,
  fires: 5.8,
  lifts: 6.6,
  up: 8.2,
  levels: 9.2,
  level: 10.7,
  arrives: 22.7,
  lands: 24.6,
  returns: 25.6,
  back: 27.2,
  hangs: 28,
  lasts: 29,
}

/** Turning the Beacon's light off and on again, in seconds: when somebody reaches for the lever, throws it and has let go, both times,
 * and how long all that takes. The light takes `fades` to go. */
export const SWITCH = {
  off: { reaches: 0.4, throws: 1, lets: 2.2 },
  on: { reaches: 9, throws: 9.6, lets: 10.8 },
  fades: 0.9,
  lasts: 11.6,
}

/** Working the lights of a stage, in seconds: how often the lever goes over to its other side, how long that takes, and how long somebody
 * does that, which is an even number of times. */
export const LIGHTS = { every: 6, takes: 0.9, lasts: 24 }

/** How far over the lever is after so many seconds of that, 0 to 1. */
export function lightsAt(time: number) {
  const over = between(time % LIGHTS.every, LIGHTS.every - LIGHTS.takes, LIGHTS.every)
  return Math.floor(time / LIGHTS.every) % 2 ? 1 - over : over
}

/** How far up the lever is after so many seconds of that, 0 to 1. The light is off then. */
export const leverAt = (time: number) =>
  between(time, SWITCH.off.throws, SWITCH.off.throws + 0.5) - between(time, SWITCH.on.throws, SWITCH.on.throws + 0.5)

/** How brightly the light shines meanwhile, 0 to 1. */
export const shineAt = (time: number) =>
  1 -
  between(time, SWITCH.off.throws + 0.3, SWITCH.off.throws + 0.3 + SWITCH.fades) +
  between(time, SWITCH.on.throws + 0.3, SWITCH.on.throws + 0.3 + SWITCH.fades)

/**
 * Which turn it is that two take, from 0, and for how long already, given an even number of `turns`. One of the two is a round
 * ahead, which is one turn longer, so each has every second turn. That last one is for whoever leaves later.
 */
export function turnOf({ lasts, turns }: { lasts: number; turns: number }, time: number) {
  const n = Math.floor(time / lasts)
  const k = n % (turns + 1)
  const isOver = k === turns
  return { k, t: time - n * lasts, isOver, isOwn: !isOver && n % 2 === 0, isMiss: k % 3 === 1 }
}

/** How far the time from one moment to another has gone by, 0 to 1, slowly at first and in the end. */
export function between(time: number, from: number, to: number): number {
  const share = Math.min(1, Math.max(0, (time - from) / (to - from)))
  return share * share * (3 - 2 * share)
}

/** How long one of two takes before it is the other one's turn, in seconds: to speak, to move, to try on a hat, to throw, to strike, to have
 * the other hand of cards, to read from the newspaper, and to point at the map; and by how much one is ahead where that is not one turn. */
export const TURNS = {
  chat: 3.2,
  ponder: 4,
  fit: 5,
  throw: 1.9,
  swing: 0.45,
  duel: DUEL.round * DUEL.rounds,
  share: 5,
  plot: 5,
  hoops: HOOPS.lasts * (HOOPS.turns + 1),
  dress: DRESSING.lasts * (DRESSING.turns + 1),
  race: RACE.ahead,
}

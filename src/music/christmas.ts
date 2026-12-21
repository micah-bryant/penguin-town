import type { RoomName } from "../sim/rooms"

const FILES = import.meta.glob<string>("./*/*.mp3", { query: "?url", import: "default", eager: true })

/** Calm songs in the Coffee Shop; bright ones on the island and in every other room. */
type Mood = "bright" | "calm"

export interface Song {
  title: string
  file: string
  mood: Mood
  /** The license it was given under, which asks for this credit. */
  license: { name: string; address: string }
  /** Where it was downloaded from. */
  source: string
}

const CC_BY = (version: string) => ({
  name: `CC BY ${version}`,
  address: `https://creativecommons.org/licenses/by/${version}/`,
})
const COMMONS = "https://commons.wikimedia.org/wiki/File:"

/** Every song, all played by Kevin MacLeod (incompetech.com). */
export const SONGS: readonly Song[] = [
  {
    title: "We Wish You a Merry Christmas",
    file: "bright/weWishYouAMerryChristmas",
    mood: "bright",
    license: CC_BY("4.0"),
    source: `${COMMONS}We_Wish_you_a_Merry_Christmas_(Kevin_MacLeod_)_(ISRC_USUAN1100369).oga`,
  },
  {
    title: "Jingle Bells",
    file: "bright/jingleBells",
    mood: "bright",
    license: CC_BY("3.0"),
    source: `${COMMONS}Jingle_Bells_(90bpm)_(Kevin_MacLeod)_(ISRC_USUAN1100187).oga`,
  },
  {
    title: "Deck the Halls",
    file: "bright/deckTheHalls",
    mood: "bright",
    license: CC_BY("3.0"),
    source: `${COMMONS}Deck_the_Halls_B_(ISRC_USUAN1100368).mp3`,
  },
  {
    title: "Up on a Housetop",
    file: "bright/upOnAHousetop",
    mood: "bright",
    license: CC_BY("3.0"),
    source: `${COMMONS}Up_on_a_Housetop_(ISRC_USUAN1100365).mp3`,
  },
  {
    title: "Dance of the Sugar Plum Fairies",
    file: "bright/danceOfTheSugarPlumFairies",
    mood: "bright",
    license: CC_BY("3.0"),
    source: `${COMMONS}Dance_of_the_Sugar_Plum_Fairies_(ISRC_USUAN1100270).oga`,
  },
  {
    title: "Angels We Have Heard on High",
    file: "bright/angelsWeHaveHeardOnHigh",
    mood: "bright",
    license: CC_BY("2.0"),
    source: `${COMMONS}Angels_We_Have_Heard_on_High_(Kevin_MacLeod)_(ISRC_USUAN1100329).oga`,
  },
  {
    title: "Silent Night",
    file: "calm/silentNight",
    mood: "calm",
    license: CC_BY("3.0"),
    source: `${COMMONS}Silent_Night_(Kevin_MacLeod)_(ISRC_USUAN1100075).oga`,
  },
  {
    title: "Jingle Bells (Calm)",
    file: "calm/jingleBellsCalm",
    mood: "calm",
    license: CC_BY("3.0"),
    source: `${COMMONS}Jingle_Bells_(Calm)_(Kevin_MacLeod)_(ISRC_USUAN1100188).oga`,
  },
  {
    title: "Oh Christmas Tree",
    file: "calm/ohChristmasTree",
    mood: "calm",
    license: CC_BY("2.0"),
    source: `${COMMONS}Oh_Christmas_Tree.ogg`,
  },
]

export const moodOf = (place: RoomName | "island"): Mood => (place === "coffeeShop" ? "calm" : "bright")

/**
 * The songs of one mood in a new random order, never starting with the song that just ended, so that no song plays
 * twice in a row when the list starts over.
 */
export function shuffle(songs: readonly Song[], last?: Song, random = Math.random): Song[] {
  const order = [...songs]
  for (let i = order.length - 1; i > 0; i--) {
    const j = Math.floor(random() * (i + 1))
    ;[order[i], order[j]] = [order[j]!, order[i]!]
  }
  if (order.length > 1 && order[0] === last) order.push(order.shift()!)
  return order
}

// Every project on micah-bryant.github.io shares one storage area, hence the prefix.
const MUTED_KEY = "penguin-town:music-muted"
/** Gentle, because it plays all the time and under other sounds. */
const VOLUME = 0.5
/** How long to wait before trying again after a song couldn't be downloaded, in milliseconds. */
const RETRY_AFTER = 30_000
/** What counts as the player asking for the page's attention, which browsers require before any sound. */
const SIGNS = ["pointerup", "keydown"]

/** What the rest of the game tells the music, and what it asks of it. */
export interface ChristmasMusic {
  readonly muted: boolean
  setMuted(muted: boolean): void
  goTo(place: RoomName | "island"): void
  /** While something with sounds of its own is open, such as A Dark Room, the music waits. */
  setHeld(held: boolean): void
}

/**
 * Christmas songs, one after another in random order, each downloaded only when it starts. Browsers only allow sound
 * once the player has clicked, tapped or typed, so the music starts then. It stops while the page is hidden, and
 * each mood goes on where it left off.
 */
export function createChristmasMusic(): ChristmasMusic {
  const players = { bright: new Audio(), calm: new Audio() }
  const queues: Record<Mood, Song[]> = { bright: [], calm: [] }
  const playing: Partial<Record<Mood, Song>> = {}
  let muted = readMuted()
  let mood: Mood = "bright"
  let held = false
  let awake = false
  let retry: ReturnType<typeof setTimeout> | undefined

  function next(of: Mood) {
    if (queues[of].length === 0)
      queues[of] = shuffle(
        SONGS.filter((song) => song.mood === of),
        playing[of],
      )
    const song = queues[of].shift()!
    playing[of] = song
    players[of].src = FILES[`./${song.file}.mp3`]!
  }
  for (const of of ["bright", "calm"] as const) {
    players[of].volume = VOLUME
    players[of].addEventListener("ended", () => {
      next(of)
      update()
    })
    // Tried again a while later, as nothing else may ask for music for the rest of the visit.
    players[of].addEventListener("error", () => {
      clearTimeout(retry)
      retry = setTimeout(update, RETRY_AFTER)
    })
  }

  function update() {
    for (const of of ["bright", "calm"] as const) {
      const player = players[of]
      const shouldPlay = awake && !muted && !held && !document.hidden && of === mood
      if (!shouldPlay) player.pause()
      else {
        // A song that couldn't be downloaded is skipped the next time music is asked for, rather than at once, so a
        // lost connection doesn't run through the whole list.
        if (!player.getAttribute("src") || player.error) next(of)
        // The game is just as good without it. Only a browser that wants a click or key first is waited for.
        player.play().then(stopWaiting, (error: unknown) => {
          if (!(error instanceof DOMException && error.name === "NotAllowedError")) stopWaiting()
        })
      }
    }
  }

  /** Kept until the browser allows sound: a key that it doesn't count, such as Escape, can't start a song. */
  function wakeUp() {
    awake = true
    setTimeout(update) // after the click itself, so that a first click on Mute music never starts a song
  }
  function stopWaiting() {
    for (const sign of SIGNS) removeEventListener(sign, wakeUp, { capture: true })
  }
  // While capturing, because dialogs keep their keys to themselves.
  for (const sign of SIGNS) addEventListener(sign, wakeUp, { capture: true })
  document.addEventListener("visibilitychange", update)

  return {
    get muted() {
      return muted
    },
    setMuted(to) {
      muted = to
      try {
        localStorage.setItem(MUTED_KEY, String(to))
      } catch {
        // Then it is forgotten when the page closes.
      }
      update()
    },
    goTo(place) {
      mood = moodOf(place)
      update()
    },
    setHeld(to) {
      held = to
      update()
    },
  }
}

function readMuted(): boolean {
  try {
    return localStorage.getItem(MUTED_KEY) === "true"
  } catch {
    return false // blocked storage is no reason to go without music
  }
}

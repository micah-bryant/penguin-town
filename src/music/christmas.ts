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

/** The Coffee Shop and the Book Room above it have the calm songs; everywhere else has the bright ones. */
const CALM_PLACES: ReadonlySet<RoomName | "island"> = new Set(["coffeeShop", "bookRoom"])

export const moodOf = (place: RoomName | "island"): Mood => (CALM_PLACES.has(place) ? "calm" : "bright")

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
const VOLUME_KEY = "penguin-town:music-volume"
/** Where the volume starts: gentle, as the music plays all the time and under other sounds. */
const FIRST_VOLUME = 0.7
/** How long to wait before trying again after a song couldn't be downloaded, in milliseconds. */
const RETRY_AFTER = 30_000
/** What counts as the player asking for the page's attention, which browsers require before any sound. */
const SIGNS = ["pointerup", "keydown"]

/** How loud the songs play at a volume. Ears hear loudness in ratios, so this makes each step of the slider sound alike. */
const loudnessAt = (volume: number) => volume ** 2

/** What the rest of the game tells the music, and what it asks of it. */
export interface ChristmasMusic {
  readonly muted: boolean
  setMuted(muted: boolean): void
  /** From 0 to 1. Turning it while muted unmutes, as the player wants to hear it. */
  readonly volume: number
  setVolume(volume: number): void
  goTo(place: RoomName | "island"): void
  /** While something with sounds of its own is open, such as A Dark Room, the music waits. */
  setHeld(held: boolean): void
}

/** The page's own mixer, through which the songs play: iPhones ignore how loud a player itself is set to play. */
interface Mixer {
  context: AudioContext
  gain: GainNode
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
  let volume = readVolume()
  let mixer: Mixer | undefined
  let mood: Mood = "bright"
  let held = false
  let awake = false
  /** Whether a song has played yet. Until one has, every click or key tries again. */
  let started = false
  let retry: ReturnType<typeof setTimeout> | undefined
  for (const player of Object.values(players)) player.volume = loudnessAt(volume) // until there is a mixer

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
    players[of].addEventListener("ended", () => {
      next(of)
      update()
    })
    // The next song, a while later rather than at once, so that a lost connection doesn't run through the whole list.
    players[of].addEventListener("error", () => {
      clearTimeout(retry)
      retry = setTimeout(() => {
        next(of)
        update()
      }, RETRY_AFTER)
    })
  }

  const isWanted = () => awake && !muted && !held && !document.hidden

  function update() {
    if (!isWanted()) void mixer?.context.suspend() // so that a phone can let its loudspeaker sleep
    for (const of of ["bright", "calm"] as const) {
      const player = players[of]
      const shouldPlay = isWanted() && of === mood
      if (!shouldPlay) player.pause()
      else {
        if (!player.getAttribute("src")) next(of)
        // A phone pauses the mixer while the page is hidden, and may let it go on without another tap.
        void mixer?.context.resume()
        player.play().then(
          () => (started = true),
          () => undefined, // the game is just as good without it
        )
      }
    }
  }

  /**
   * Every click or key: a browser that paused the mixer, as phones do while the page is hidden, lets it go on only now.
   * Until a song has played, it also tries to start one, as a key the browser doesn't count, such as Escape, can't.
   */
  function wakeUp() {
    awake = true
    mixer ??= createMixer(players, loudnessAt(volume))
    if (isWanted()) void mixer?.context.resume()
    if (!started) setTimeout(update) // after the click itself, so that a first click on Mute music never starts a song
  }
  // While capturing, because dialogs keep their keys to themselves.
  for (const sign of SIGNS) addEventListener(sign, wakeUp, { capture: true })
  document.addEventListener("visibilitychange", update)

  const music: ChristmasMusic = {
    get muted() {
      return muted
    },
    setMuted(to) {
      muted = to
      remember(MUTED_KEY, String(to))
      update()
    },
    get volume() {
      return volume
    },
    setVolume(to) {
      volume = to
      // Gliding there, as a sudden jump while the slider is dragged can click.
      if (mixer) mixer.gain.gain.setTargetAtTime(loudnessAt(to), mixer.context.currentTime, 0.02)
      else for (const player of Object.values(players)) player.volume = loudnessAt(to)
      remember(VOLUME_KEY, String(to))
      if (muted) music.setMuted(false)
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
  return music
}

/** Made on the first click or key, as browsers only let a mixer start then. Without one, the players set the volume. */
function createMixer(players: Record<Mood, HTMLAudioElement>, loudness: number): Mixer | undefined {
  try {
    const context = new AudioContext()
    const gain = context.createGain()
    gain.gain.value = loudness
    gain.connect(context.destination)
    for (const player of Object.values(players)) {
      context.createMediaElementSource(player).connect(gain)
      player.volume = 1
    }
    return { context, gain }
  } catch {
    return undefined // an old or locked-down browser; the players still play
  }
}

function remember(key: string, value: string) {
  try {
    localStorage.setItem(key, value)
  } catch {
    // Then it is forgotten when the page closes.
  }
}

function readVolume(): number {
  try {
    const kept = Number(localStorage.getItem(VOLUME_KEY) ?? FIRST_VOLUME)
    return kept >= 0 && kept <= 1 ? kept : FIRST_VOLUME // anything else was not written by the game
  } catch {
    return FIRST_VOLUME
  }
}

function readMuted(): boolean {
  try {
    return localStorage.getItem(MUTED_KEY) === "true"
  } catch {
    return false // blocked storage is no reason to go without music
  }
}

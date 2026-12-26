import "./style.css"
import { CHRISTMAS } from "./christmas"
import { createForesight } from "./foresight"
import { createVisits } from "./inside"
import { bringToLife, GEAR_MODELS, type GearModels } from "./life"
import { type Limb, loadModels, loadPenguin, type Model } from "./render/assets"
import { removeOldFiles } from "./render/files"
import { createGround } from "./render/ground"
import { createIsland } from "./render/island"
import { createView, DAYLIGHT, setBehindAGame, type View } from "./render/scene"
import { ISLAND_SHADOWS } from "./render/shadows"
import { createPicker, createTown } from "./render/town"
import type { ThingType } from "./sim/catalog"
import type { GameName } from "./sim/rooms"
import { TOWN } from "./sim/town"
import { createChristmasMusic } from "./music/christmas"
import { createMusicControls, createMusicCredits } from "./ui/christmasMusic"
import { createCheckers } from "./ui/checkers"
import { createChess } from "./ui/chess"
import { createCoffeeCatch } from "./ui/coffeeCatch"
import { createColdFeet } from "./ui/coldFeet"
import { createDarkRoom } from "./ui/darkRoom"
import { createDoorways } from "./ui/doorways"
import { createFishingHole } from "./ui/fishingHole"
import { createFrostyFour } from "./ui/frostyFour"
import { createMancala } from "./ui/mancala"
import { createNutsAndGears } from "./ui/nutsAndGears"
import { createSnowInvaders } from "./ui/snowInvaders"
import { createStarRun } from "./ui/starRun"
import { createIslandMenu } from "./ui/islandMenu"
import { createStats } from "./ui/stats"

/** How far from the middle the view can go, a little past the coast. */
const REACH = 39
/** What stands on the island today, once each: only that is downloaded. */
const STANDING = [...new Set(TOWN.map(({ type }) => type))]
/** The windows that games are played in. */
const OPEN_GAME = "dialog.arcade[open], dialog.table-game[open], dialog.dark-room[open]"
/** The games with sounds of their own, which the Christmas music makes way for. */
const WITH_SOUND = "dialog.dark-room[open]"

/**
 * Opens the game that another phone invited this one to, when the page was opened from the invitation's link. The link
 * is then taken off the address, so that reloading the page doesn't answer the same invitation again.
 */
function joinFromLink(tableGames: Record<string, { join(code: string, secret?: string): void }>) {
  const invitation = new URLSearchParams(location.hash.slice(1))
  const [game, code] = [invitation.get("game") ?? "", invitation.get("join")]
  if (code === null) return
  history.replaceState(null, "", location.pathname + location.search)
  if (Object.hasOwn(tableGames, game)) tableGames[game]!.join(code, invitation.get("key") ?? undefined)
}

interface Downloads {
  models: Record<ThingType, Model>
  penguin: Limb[]
  farPenguin: Limb[]
  /** What penguins outdoors have with them. */
  gear: GearModels
}

function startGame(canvas: HTMLCanvasElement, view: View, { models, penguin, farPenguin, gear }: Downloads) {
  view.scene.add(createIsland(), createGround(), createTown(models))
  const music = CHRISTMAS ? createChristmasMusic() : undefined
  const musicControls = music && createMusicControls(music)
  const tableGames = {
    chess: createChess(),
    checkers: createCheckers(),
    frostyFour: createFrostyFour(),
    mancala: createMancala(),
  }
  const forOne = {
    snowInvaders: createSnowInvaders(),
    starRun: createStarRun(),
    coldFeet: createColdFeet(),
    nutsAndGears: createNutsAndGears(),
    coffeeCatch: createCoffeeCatch(),
    fishingHole: createFishingHole(),
    aDarkRoom: createDarkRoom(),
  }
  const isTableGame = (game: GameName): game is keyof typeof tableGames => Object.hasOwn(tableGames, game)
  // Whichever way a game window opens or closes, including from an invitation link, the view behind it is told.
  new MutationObserver(() => {
    setBehindAGame(document.querySelector(OPEN_GAME) !== null)
    music?.setHeld(document.querySelector(WITH_SOUND) !== null)
  }).observe(document.body, { subtree: true, attributeFilter: ["open"] })
  joinFromLink(tableGames)
  // Opened in a tab that already shows the game, an invitation only changes the end of the address.
  window.addEventListener("hashchange", () => location.hash.includes("&join=") && location.reload())
  const goInside = createVisits(
    penguin,
    {
      onEnter: () => view.stop(),
      onArrive: (room) => music?.goTo(room),
      onLeave() {
        music?.goTo("island")
        view.start(drawFrame)
      },
      onPlay: (game) => (isTableGame(game) ? tableGames[game].open() : forOne[game]()),
    },
    musicControls ? [musicControls()] : [],
  )
  createIslandMenu(goInside, musicControls ? [musicControls()] : [], music ? [createMusicCredits()] : [])
  createDoorways(canvas, createPicker(models, view.camera, canvas), goInside)

  const showStats = new URLSearchParams(location.search).has("stats") ? createStats(view.renderer) : undefined
  const live = bringToLife(view, penguin, gear, farPenguin)
  const foresee = createForesight()
  const drawFrame = (seconds: number) => {
    live(seconds)
    foresee(view.controls.target, view.controls.getDistance(), seconds)
    showStats?.(seconds)
  }
  view.start(drawFrame)
}

async function start() {
  const status = document.querySelector<HTMLElement>("#status")!
  let problem = "It needs a browser with WebGL 2 turned on."
  try {
    const canvas = document.querySelector<HTMLCanvasElement>("#view")!
    const view = createView(canvas, {
      reach: REACH,
      shadows: ISLAND_SHADOWS,
      light: DAYLIGHT,
      distances: [8, 130],
      keys: window,
    })
    problem = "Some of it didn't download. Check your connection and reload the page."
    const [models, penguin, farPenguin, gear] = await Promise.all([
      loadModels(STANDING),
      loadPenguin(),
      loadPenguin("penguinFar"),
      loadModels(GEAR_MODELS),
    ])
    problem = "Something went wrong. Reloading the page may help."
    startGame(canvas, view, { models, penguin, farPenguin, gear })
    status.hidden = true
    removeOldFiles().catch(() => {}) // they are looked for again on the next visit
  } catch (error) {
    console.error(error)
    status.textContent = `Penguin Town couldn't start. ${problem}`
  }
}

void start()

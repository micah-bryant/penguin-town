import "./style.css"
import { startAutosave } from "./autosave"
import { CHRISTMAS } from "./christmas"
import { createVisits } from "./inside"
import { bringToLife } from "./life"
import { type Limb, loadModel, loadObjectModels, loadPenguin, type Model } from "./render/assets"
import { createIsland } from "./render/island"
import { ObjectLayer } from "./render/objects"
import { Picker, PlacementGuide } from "./render/placement"
import { createView, setBehindAGame, type View } from "./render/scene"
import type { ObjectType } from "./sim/catalog"
import type { GameName } from "./sim/rooms"
import { GRID_SIZE } from "./sim/grid"
import { writeSave } from "./sim/save"
import { Island } from "./sim/state"
import { Tools } from "./tools"
import { createChristmasMusic } from "./music/christmas"
import { createBuildMenu } from "./ui/buildMenu"
import { createMusicControls, createMusicCredits } from "./ui/christmasMusic"
import { createCheckers } from "./ui/checkers"
import { createChess } from "./ui/chess"
import { createCoffeeCatch } from "./ui/coffeeCatch"
import { createColdFeet } from "./ui/coldFeet"
import { createDarkRoom } from "./ui/darkRoom"
import { createFishingHole } from "./ui/fishingHole"
import { createFrostyFour } from "./ui/frostyFour"
import { createMancala } from "./ui/mancala"
import { createNutsAndGears } from "./ui/nutsAndGears"
import { createSnowInvaders } from "./ui/snowInvaders"
import { createStarRun } from "./ui/starRun"
import { createInspector } from "./ui/inspector"
import { createIslandMenu } from "./ui/islandMenu"
import { createNotice } from "./ui/notice"
import { createPlaceBar } from "./ui/placeBar"
import { createStats } from "./ui/stats"

/** The windows that games are played in. */
const OPEN_GAME = "dialog.arcade[open], dialog.table-game[open], dialog.dark-room[open]"
/** The games with sounds of their own, which the Christmas music makes way for. */
const WITH_SOUND = "dialog.dark-room[open]"

/**
 * Opens the game that another phone invited this one to, when the page was opened from the invitation's link. The link
 * is then taken off the address, so that reloading the page doesn't answer the same invitation again.
 */
function joinFromLink(tableGames: Record<string, { join(code: string): void }>) {
  const invitation = new URLSearchParams(location.hash.slice(1))
  const [game, code] = [invitation.get("game") ?? "", invitation.get("join")]
  if (code === null) return
  history.replaceState(null, "", location.pathname + location.search)
  if (Object.hasOwn(tableGames, game)) tableGames[game]!.join(code)
}

interface Downloads {
  models: Record<ObjectType, Model>
  penguin: Limb[]
  /** What penguins outdoors have with them. */
  gear: { pet: Model; tube: Model }
}

function startGame(canvas: HTMLCanvasElement, view: View, { models, penguin, gear }: Downloads) {
  const island = new Island()
  const layer = new ObjectLayer(models)
  const guide = new PlacementGuide(models)
  view.scene.add(createIsland(), layer.group, guide.group)
  island.onChange(() => layer.update(island))

  const { takeOver } = startAutosave(island, createNotice())
  const music = CHRISTMAS ? createChristmasMusic() : undefined
  const musicControls = music && createMusicControls(music)
  createIslandMenu(
    {
      getSave: () => writeSave(island.objects),
      onReplace(objects) {
        takeOver()
        island.load(objects)
      },
    },
    musicControls ? [musicControls()] : [],
    music ? [createMusicCredits()] : [],
  )
  const showChosen = createBuildMenu(island, (type) => tools.build(type))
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
  const showSelected = createInspector({
    onGoInside: goInside,
    onMove: (id) => tools.startMoving(id),
    onRemove: (id) => island.remove(id),
    onClose: () => tools.deselect(),
  })
  const showHolding = createPlaceBar({
    onPlace: () => tools.confirm(),
    onRotate: () => tools.rotate(),
    onCancel: () => tools.deselect(),
  })
  const tools = new Tools({
    canvas,
    controls: view.controls,
    picker: new Picker(view.camera, canvas),
    guide,
    layer,
    island,
    onStatus({ selected, holding }) {
      showSelected(selected)
      showHolding(holding)
      showChosen(holding?.moving ? undefined : holding?.type)
    },
  })

  const showStats = new URLSearchParams(location.search).has("stats") ? createStats(view.renderer) : undefined
  const live = bringToLife(island, view, penguin, gear)
  const drawFrame = (seconds: number) => {
    live(seconds)
    showStats?.(seconds)
  }
  tools.refresh() // shows what is already built
  view.start(drawFrame)
}

async function start() {
  const status = document.querySelector<HTMLElement>("#status")!
  let problem = "It needs a browser with WebGL 2 turned on."
  try {
    const canvas = document.querySelector<HTMLCanvasElement>("#view")!
    const view = createView(canvas, { reach: GRID_SIZE / 2, shadowSize: 2048, distances: [8, 95], keys: window })
    problem = "Some of it didn't download. Check your connection and reload the page."
    const [models, penguin, pet, tube] = await Promise.all([
      loadObjectModels(),
      loadPenguin(),
      loadModel("pet"),
      loadModel("tube"),
    ])
    problem = "Something went wrong. Reloading the page may help."
    startGame(canvas, view, { models, penguin, gear: { pet, tube } })
    status.hidden = true
  } catch (error) {
    console.error(error)
    status.textContent = `Penguin Town couldn't start. ${problem}`
  }
}

void start()

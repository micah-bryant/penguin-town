import "./style.css"
import { startAutosave } from "./autosave"
import { createVisits } from "./inside"
import { bringToLife } from "./life"
import { type Limb, loadModel, loadObjectModels, loadPenguin, type Model } from "./render/assets"
import { createIsland } from "./render/island"
import { ObjectLayer } from "./render/objects"
import { Picker, PlacementGuide } from "./render/placement"
import { createView, type View } from "./render/scene"
import type { ObjectType } from "./sim/catalog"
import { CLASSIC_LAYOUT } from "./sim/classicLayout"
import { GRID_SIZE } from "./sim/grid"
import { writeSave } from "./sim/save"
import { Island } from "./sim/state"
import { Tools } from "./tools"
import { createBuildMenu } from "./ui/buildMenu"
import { createFrostyFour } from "./ui/frostyFour"
import { createHud } from "./ui/hud"
import { createInspector } from "./ui/inspector"
import { createIslandMenu } from "./ui/islandMenu"
import { createNotice } from "./ui/notice"
import { createPlaceBar } from "./ui/placeBar"
import { createStats } from "./ui/stats"

/** On a rich island the coins change every frame, which is more often than anyone can read. */
const COIN_DISPLAY_SECONDS = 0.1

interface Downloads {
  models: Record<ObjectType, Model>
  penguin: Limb[]
  pet: Model
}

function startGame(canvas: HTMLCanvasElement, view: View, { models, penguin, pet }: Downloads) {
  const island = new Island()
  const layer = new ObjectLayer(models)
  const guide = new PlacementGuide(models)
  view.scene.add(createIsland(), layer.group, guide.group)
  island.onChange(() => layer.update(island))

  // Hidden tabs draw no frames but still earn, so this also runs before every save.
  let earnedUntil = performance.now()
  const earn = () => {
    const now = performance.now()
    island.advance((now - earnedUntil) / 1000)
    earnedUntil = now
  }
  const getSave = () => {
    earn()
    return writeSave(island)
  }

  const { takeOver } = startAutosave(island, getSave, createNotice())
  const openIslandMenu = createIslandMenu({
    getSave,
    onUpload(saved) {
      takeOver()
      island.load(saved)
    },
    onNewIsland() {
      takeOver()
      island.reset()
    },
    onClassicLayout() {
      takeOver()
      island.load({ coins: island.coins, objects: CLASSIC_LAYOUT })
    },
    onFreeBuild: () => island.giveFreeBuildCoins(),
  })
  const hud = createHud(openIslandMenu)
  const showChosen = createBuildMenu(island, (type) => tools.build(type))
  const goInside = createVisits(penguin, {
    onEnter: () => view.stop(),
    onLeave: () => view.start(drawFrame),
    onPlay: createFrostyFour(),
  })
  const showSelected = createInspector(island, {
    onGoInside: goInside,
    onUpgrade: (id) => island.upgrade(id),
    onMove: (id) => tools.startMoving(id),
    onSell: (id) => island.sell(id),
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
  let shownCoins: number | undefined
  const showCoins = () => {
    const coins = Math.floor(island.coins)
    if (coins === shownCoins) return
    shownCoins = coins
    hud.showCoins(coins)
    tools.refresh() // something may have become affordable
  }
  const showIsland = () => {
    hud.showSummary(island.summary)
    showCoins()
  }
  island.onChange(showIsland)
  showIsland()

  const live = bringToLife(island, view, penguin, pet)
  let sinceShown = 0
  const drawFrame = (seconds: number) => {
    earn()
    sinceShown += seconds
    if (sinceShown > COIN_DISPLAY_SECONDS) {
      sinceShown = 0
      showCoins()
    }
    live(seconds)
    showStats?.(seconds)
  }
  view.start(drawFrame)
}

async function start() {
  const status = document.querySelector<HTMLElement>("#status")!
  let problem = "It needs a browser with WebGL 2 turned on."
  try {
    const canvas = document.querySelector<HTMLCanvasElement>("#view")!
    const view = createView(canvas, { reach: GRID_SIZE / 2, distances: [8, 75], keys: window })
    problem = "Some of it didn't download. Check your connection and reload the page."
    const [models, penguin, pet] = await Promise.all([loadObjectModels(), loadPenguin(), loadModel("pet")])
    problem = "Something went wrong. Reloading the page may help."
    startGame(canvas, view, { models, penguin, pet })
    status.hidden = true
  } catch (error) {
    console.error(error)
    status.textContent = `Penguin Tycoon couldn't start. ${problem}`
  }
}

void start()

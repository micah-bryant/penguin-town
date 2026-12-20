import "./style.css"
import { startAutosave } from "./autosave"
import { bringToLife } from "./life"
import { loadObjectModels, loadPenguin, type Model, type Part } from "./render/assets"
import { createIsland } from "./render/island"
import { ObjectLayer } from "./render/objects"
import { Picker, PlacementGuide } from "./render/placement"
import { createView, type View } from "./render/scene"
import type { ObjectType } from "./sim/catalog"
import { writeSave } from "./sim/save"
import { Island } from "./sim/state"
import { Tools } from "./tools"
import { createBuildMenu } from "./ui/buildMenu"
import { createHud } from "./ui/hud"
import { createInspector } from "./ui/inspector"
import { createIslandMenu } from "./ui/islandMenu"
import { createNotice } from "./ui/notice"
import { createPlaceBar } from "./ui/placeBar"
import { createStats } from "./ui/stats"

/** On a rich island the coins change every frame, which is more often than anyone can read. */
const COIN_DISPLAY_SECONDS = 0.1

function startGame(canvas: HTMLCanvasElement, view: View, models: Record<ObjectType, Model>, penguin: Part[]) {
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
    onFreeBuild: () => island.giveFreeBuildCoins(),
  })
  const hud = createHud(openIslandMenu)
  const showChosen = createBuildMenu(island, (type) => tools.build(type))
  const showSelected = createInspector(island, {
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

  const live = bringToLife(island, view, penguin)
  let sinceShown = 0
  view.start((seconds) => {
    earn()
    sinceShown += seconds
    if (sinceShown > COIN_DISPLAY_SECONDS) {
      sinceShown = 0
      showCoins()
    }
    live(seconds)
    showStats?.(seconds)
  })
}

async function start() {
  const status = document.querySelector<HTMLElement>("#status")!
  let problem = "It needs a browser with WebGL 2 turned on."
  try {
    const canvas = document.querySelector<HTMLCanvasElement>("#view")!
    const view = createView(canvas)
    problem = "Some of it didn't download. Check your connection and reload the page."
    const [models, penguin] = await Promise.all([loadObjectModels(), loadPenguin()])
    problem = "Something went wrong. Reloading the page may help."
    startGame(canvas, view, models, penguin)
    status.hidden = true
  } catch (error) {
    console.error(error)
    status.textContent = `Penguin Tycoon couldn't start. ${problem}`
  }
}

void start()

import "./style.css"
import type { BufferGeometry } from "three"
import { startAutosave } from "./autosave"
import { createIsland } from "./render/island"
import { ObjectLayer } from "./render/objects"
import { placeholderGeometry } from "./render/placeholders"
import { Picker, PlacementGuide } from "./render/placement"
import { createView } from "./render/scene"
import { OBJECT_TYPES, type ObjectType } from "./sim/catalog"
import { writeSave } from "./sim/save"
import { Island } from "./sim/state"
import { Tools } from "./tools"
import { createBuildMenu } from "./ui/buildMenu"
import { createHud } from "./ui/hud"
import { createInspector } from "./ui/inspector"
import { createNotice } from "./ui/notice"
import { createPlaceBar } from "./ui/placeBar"
import { createSaveDialog } from "./ui/saveDialog"
import { createStats } from "./ui/stats"

/** On a rich island the coins change every frame, which is more often than anyone can read. */
const COIN_DISPLAY_SECONDS = 0.1

function start() {
  const canvas = document.querySelector<HTMLCanvasElement>("#view")!
  const view = createView(canvas)
  const island = new Island()

  const geometries = Object.fromEntries(
    OBJECT_TYPES.map((type) => [type, placeholderGeometry(type)]),
  ) as Record<ObjectType, BufferGeometry>
  const layer = new ObjectLayer(geometries)
  const guide = new PlacementGuide(geometries)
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
  const openSaveDialog = createSaveDialog({
    getSave,
    onUpload(saved) {
      takeOver()
      island.load(saved)
    },
    onNewIsland() {
      takeOver()
      island.reset()
    },
  })
  const hud = createHud(openSaveDialog)
  const menu = createBuildMenu((type) => tools.build(type))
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
      menu.showChosen(holding?.moving ? undefined : holding?.type)
    },
  })

  const showStats = new URLSearchParams(location.search).has("stats") ? createStats(view.renderer) : undefined
  let shownCoins: number | undefined
  const showCoins = () => {
    const coins = Math.floor(island.coins)
    if (coins === shownCoins) return
    shownCoins = coins
    hud.showCoins(coins)
    menu.showAffordable(coins)
    tools.refresh() // something may have become affordable
  }
  const showIsland = () => {
    hud.showSummary(island.summary)
    showCoins()
  }
  island.onChange(showIsland)
  showIsland()

  let sinceShown = 0
  view.start((seconds) => {
    earn()
    sinceShown += seconds
    if (sinceShown > COIN_DISPLAY_SECONDS) {
      sinceShown = 0
      showCoins()
    }
    showStats?.(seconds)
  })
}

try {
  start()
} catch (error) {
  console.error(error)
  const message = document.querySelector<HTMLElement>("#fatal")!
  message.textContent = "Penguin Tycoon couldn't start. It needs a browser with WebGL 2 turned on."
  message.hidden = false
}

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

  const notify = createNotice()
  const { saveNow } = startAutosave(island, notify)
  const openSaveDialog = createSaveDialog({
    getSave: () => writeSave(island),
    onUpload(saved) {
      island.load(saved)
      saveNow()
    },
    onNewIsland() {
      island.reset()
      saveNow()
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
  const showSummary = () => hud.showSummary(island.summary)
  island.onChange(showSummary)
  showSummary()

  let shownCoins: number | undefined
  view.start((seconds) => {
    island.advance(seconds)
    const coins = Math.floor(island.coins)
    if (coins !== shownCoins) {
      shownCoins = coins
      hud.showCoins(coins)
      menu.showAffordable(coins)
      tools.refresh() // something may have become affordable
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

import "./style.css"
import type { BufferGeometry } from "three"
import { createIsland } from "./render/island"
import { ObjectLayer } from "./render/objects"
import { placeholderGeometry } from "./render/placeholders"
import { GroundPicker, PlacementGuide } from "./render/placement"
import { createView } from "./render/scene"
import { OBJECT_TYPES, type ObjectType } from "./sim/catalog"
import { Island } from "./sim/state"
import { Tools } from "./tools"
import { createBuildMenu } from "./ui/buildMenu"
import { createInspector } from "./ui/inspector"
import { createPlaceBar } from "./ui/placeBar"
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

  const showChosen = createBuildMenu((type) => tools.build(type))
  const showSelected = createInspector({
    onMove: (id) => tools.startMoving(id),
    onSell: (id) => island.remove(id),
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
    picker: new GroundPicker(view.camera, canvas),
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
  view.start((seconds) => showStats?.(seconds))
}

try {
  start()
} catch (error) {
  console.error(error)
  const message = document.querySelector<HTMLElement>("#fatal")!
  message.textContent = "Penguin Tycoon couldn't start. It needs a browser with WebGL 2 turned on."
  message.hidden = false
}

import "./style.css"
import { createIsland } from "./render/island"
import { createView } from "./render/scene"
import { createStats } from "./ui/stats"

function start() {
  const view = createView(document.querySelector<HTMLCanvasElement>("#view")!)
  view.scene.add(createIsland())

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

import type { WebGLRenderer } from "three"

/** Small speed readout, shown when the page address ends in ?stats. */
export function createStats(renderer: WebGLRenderer): (seconds: number) => void {
  const box = document.createElement("output")
  box.className = "stats"
  document.body.append(box)

  let frames = 0
  let elapsed = 0
  return (seconds) => {
    frames++
    elapsed += seconds
    if (elapsed < 0.5) return
    const { calls, triangles } = renderer.info.render
    box.textContent = `${Math.round(frames / elapsed)} fps | ${calls} draw calls | ${triangles} triangles`
    frames = elapsed = 0
  }
}

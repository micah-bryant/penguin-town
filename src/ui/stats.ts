import type { WebGLRenderer } from "three"

/** Small speed readout, shown when the page address ends in ?stats. */
export function createStats(renderer: WebGLRenderer): (seconds: number) => void {
  const box = document.createElement("output")
  box.className = "stats"
  document.body.append(box)

  let counted = renderer.info.render.frame
  let elapsed = 0
  return (seconds) => {
    elapsed += seconds
    if (elapsed < 0.5) return
    const { frame, calls, triangles } = renderer.info.render // `frame` counts real draws, so a view that skips drawing shows a lower rate
    box.textContent = `${Math.round((frame - counted) / elapsed)} fps | ${calls} draw calls | ${triangles} triangles`
    counted = frame
    elapsed = 0
  }
}

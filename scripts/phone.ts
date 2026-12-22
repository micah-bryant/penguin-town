// Measures how heavy the built game is for an ordinary phone, and prints it beside what is healthy.
//   scripts/box.sh --phone npm run phone
// The browser gets a phone's screen, and a processor and a mobile network as slow as the numbers of Google's Lighthouse
// for a mid-range phone; the container gets a phone's memory. There is no graphics chip in it, so nothing is drawn here:
// what a phone's would have to do is counted instead. Only a real phone shows how smooth that is.
import { execFileSync } from "node:child_process"
import { mkdtempSync, readFileSync } from "node:fs"
import { createSecureServer } from "node:http2"
import { tmpdir } from "node:os"
import { extname, join, normalize } from "node:path"
import { gzipSync } from "node:zlib"
import { chromium, devices, type Page } from "@playwright/test"

/**
 * How much slower the processor is, and the network, as Lighthouse has them for a mid-range phone:
 * https://github.com/GoogleChrome/lighthouse/blob/main/docs/throttling.md
 */
const SLOWER = 4
const NETWORK = { offline: false, latency: 150, downloadThroughput: 1.6e6 / 8, uploadThroughput: 750e3 / 8 }
/** Pictures that a measurement goes over. */
const PICTURES = 180

/**
 * What is healthy. Script is advice from Meta (https://developers.meta.com/vr/documentation/web/webxr-perf-workflow/)
 * and calls from PlayCanvas (https://developer.playcanvas.com/user-manual/optimization/guidelines/). For triangles there
 * is only rough advice, and the rest are goals of our own.
 */
const HEALTHY = {
  "script a picture, ms": 2,
  "draw calls": 150,
  "triangles, thousands": 300,
  "corners, thousands": 300,
  "sent to the chip a picture, KB": 100,
  "shapes in memory, MB": 15,
  "pictures and shadows in memory, MB": 40,
} as const
type Measures = Record<keyof typeof HEALTHY, number>

const TYPES: Record<string, string> = {
  ".html": "text/html",
  ".js": "text/javascript",
  ".css": "text/css",
  ".svg": "image/svg+xml",
  ".glb": "model/gltf-binary",
  ".mp3": "audio/mpeg",
}

/** Serves the built game as GitHub Pages does: over HTTP/2, all but the music compressed. Needs a certificate, which is made up. */
function serve(): Promise<string> {
  const folder = mkdtempSync(join(tmpdir(), "phone-"))
  const [key, cert] = [join(folder, "key"), join(folder, "cert")]
  const request = ["req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "1", "-subj", "/CN=localhost"]
  execFileSync("openssl", [...request, "-keyout", key, "-out", cert], { stdio: "ignore" })
  const server = createSecureServer({ key: readFileSync(key), cert: readFileSync(cert) }, (asked, answer) => {
    const path = normalize(new URL(asked.url, "https://localhost").pathname.replace("/penguin-town/", "/"))
    const file = path.endsWith("/") ? `${path}index.html` : path
    try {
      const body = readFileSync(join("dist", file))
      const isMusic = extname(file) === ".mp3"
      answer.setHeader("content-type", TYPES[extname(file)] ?? "application/octet-stream")
      if (!isMusic) answer.setHeader("content-encoding", "gzip")
      answer.end(isMusic ? body : gzipSync(body))
    } catch {
      answer.writeHead(404).end()
    }
  })
  return new Promise((resolve) =>
    server.listen(0, "localhost", () => {
      const address = server.address() as { port: number }
      resolve(`https://localhost:${address.port}/penguin-town/`)
    }),
  )
}

interface Tally {
  isCounting: boolean
  pictures: number
  calls: number
  triangles: number
  corners: number
  sent: number
  shapes: number
  textures: number
  longest: number
  /** How long the script took for each picture, in milliseconds. */
  took: number[]
}

/** Runs in the page before the game: counts what is asked of the graphics chip, and leaves out the drawing itself. */
function countDrawing() {
  const tally: Tally = {
    isCounting: false,
    pictures: 0,
    calls: 0,
    triangles: 0,
    corners: 0,
    sent: 0,
    shapes: 0,
    textures: 0,
    longest: 0,
    took: [],
  }
  Object.assign(window, { tally })
  new PerformanceObserver((list) => {
    for (const { duration } of list.getEntries()) tally.longest = Math.max(tally.longest, duration)
  }).observe({ entryTypes: ["longtask"] })
  const gl = WebGL2RenderingContext.prototype
  const { bufferData, bufferSubData, texStorage2D, texImage2D, deleteBuffer, deleteTexture } = gl
  const sizes = new WeakMap<WebGLBuffer | WebGLTexture, number>()
  /** How many different corners an index names, which is how many the chip works out if it does so once for each. */
  const distinct = new WeakMap<WebGLBuffer, number>()
  const resize = (what: WebGLBuffer | WebGLTexture, to: number, kind: "shapes" | "textures") => {
    tally[kind] += to - (sizes.get(what) ?? 0)
    sizes.set(what, to)
  }
  gl.bufferData = function (this: WebGL2RenderingContext, ...args: unknown[]) {
    const [target, data] = args as [number, ArrayBufferView | number]
    const isIndex = target === this.ELEMENT_ARRAY_BUFFER
    const buffer = this.getParameter(isIndex ? this.ELEMENT_ARRAY_BUFFER_BINDING : this.ARRAY_BUFFER_BINDING)
    if (buffer) resize(buffer, typeof data === "number" ? data : data.byteLength, "shapes")
    if (isIndex && typeof data !== "number") distinct.set(buffer, new Set(data as Uint32Array).size)
    return Reflect.apply(bufferData, this, args)
  }
  gl.bufferSubData = function (this: WebGL2RenderingContext, ...args: unknown[]) {
    const [, , data, , length] = args as [number, number, Uint8Array, number?, number?]
    if (tally.isCounting) tally.sent += length ? length * data.BYTES_PER_ELEMENT : data.byteLength
    return Reflect.apply(bufferSubData, this, args)
  } as typeof bufferSubData
  const keep = (context: WebGL2RenderingContext, target: number, format: number, dots: number) => {
    const texture = context.getParameter(context.TEXTURE_BINDING_2D)
    const bytes = { [context.R8]: 1, [context.DEPTH_COMPONENT16]: 2 }[format] ?? 4
    if (target === context.TEXTURE_2D && texture) resize(texture, dots * bytes, "textures")
  }
  gl.texStorage2D = function (target, levels, format, width, height) {
    keep(this, target, format, width * height)
    return texStorage2D.call(this, target, levels, format, width, height)
  }
  gl.texImage2D = function (this: WebGL2RenderingContext, ...args: unknown[]) {
    // Its short form takes a picture, and its long one a size.
    const [target, level, format, width, height] = args as [number, number, number, number, number]
    if (level === 0 && args.length > 6) keep(this, target, format, width * height)
    return Reflect.apply(texImage2D, this, args)
  } as typeof texImage2D
  gl.deleteBuffer = function (buffer) {
    if (buffer) resize(buffer, 0, "shapes")
    return deleteBuffer.call(this, buffer)
  }
  gl.deleteTexture = function (texture) {
    if (texture) resize(texture, 0, "textures")
    return deleteTexture.call(this, texture)
  }
  /** Whether the script now running for the screen's next picture has drawn anything. */
  let isDrawing = false
  const count = (
    context: WebGL2RenderingContext,
    mode: number,
    corners: number,
    copies: number,
    isIndexed: boolean,
  ) => {
    isDrawing = true
    if (!tally.isCounting) return
    tally.calls++
    if (mode === context.TRIANGLES) tally.triangles += (corners / 3) * copies
    const index = isIndexed && context.getParameter(context.ELEMENT_ARRAY_BUFFER_BINDING)
    tally.corners += Math.min(corners, (index && distinct.get(index)) || corners) * copies
  }
  gl.drawArrays = function (mode, _, corners) {
    count(this, mode, corners, 1, false)
  }
  gl.drawElements = function (mode, corners) {
    count(this, mode, corners, 1, true)
  }
  gl.drawArraysInstanced = function (mode, _, corners, copies) {
    count(this, mode, corners, copies, false)
  }
  gl.drawElementsInstanced = function (mode, corners, _, __, copies) {
    count(this, mode, corners, copies, true)
  }
  const { requestAnimationFrame: request } = window
  window.requestAnimationFrame = (draw) =>
    request((time) => {
      const start = performance.now()
      isDrawing = false
      draw(time)
      if (!isDrawing) return // it was something else that waits for the screen, such as Playwright
      tally.pictures++
      tally.took.push(performance.now() - start)
    })
}

const tallyOf = (page: Page) => page.evaluate(() => (window as unknown as { tally: Tally }).tally)

/** Waits until so many more pictures have been drawn, however long each takes. */
async function drawn(page: Page, pictures: number) {
  const { pictures: before } = await tallyOf(page)
  const until = before + pictures
  await page.waitForFunction((goal) => (window as unknown as { tally: Tally }).tally.pictures >= goal, until)
}

/**
 * What a picture costs now. The time is that of the middle one, as some take longer when this computer is busy.
 */
async function measure(page: Page): Promise<Measures> {
  await drawn(page, 60) // whatever has only just come into view is ready by then
  // Time first and counts after, since counting takes time too.
  await page.evaluate(() => void ((window as unknown as { tally: Tally }).tally.took = []))
  await drawn(page, PICTURES)
  const { took } = await tallyOf(page)
  await page.evaluate(() => {
    const { tally } = window as unknown as { tally: Tally }
    Object.assign(tally, { isCounting: true, calls: 0, triangles: 0, corners: 0, sent: 0 })
  })
  const { pictures: before } = await tallyOf(page)
  await drawn(page, PICTURES)
  const end = await tallyOf(page)
  await page.evaluate(() => void ((window as unknown as { tally: Tally }).tally.isCounting = false))
  const each = (key: "calls" | "triangles" | "corners" | "sent") => end[key] / (end.pictures - before)
  return {
    "script a picture, ms": took.toSorted((a, b) => a - b)[Math.floor(took.length / 2)]!,
    "draw calls": each("calls"),
    "triangles, thousands": each("triangles") / 1000,
    "corners, thousands": each("corners") / 1000,
    "sent to the chip a picture, KB": each("sent") / 1024,
    "shapes in memory, MB": end.shapes / 1024 ** 2,
    "pictures and shadows in memory, MB": end.textures / 1024 ** 2,
  }
}

const address = await serve()
const browser = await chromium.launch({ args: ["--enable-unsafe-swiftshader"] })
const views: Record<string, Measures> = {}
const starts: Record<string, Record<string, number>> = {}
for (const christmas of ["off", "on"]) {
  const context = await browser.newContext({ ...devices["Pixel 7"], ignoreHTTPSErrors: true })
  const page = await context.newPage()
  page.on("pageerror", (error) => {
    throw error
  })
  await page.addInitScript(countDrawing)
  const session = await context.newCDPSession(page)
  await session.send("Network.enable")
  await session.send("Network.emulateNetworkConditions", NETWORK)
  await session.send("Emulation.setCPUThrottlingRate", { rate: SLOWER })
  let [files, bytes] = [0, 0]
  session.on("Network.loadingFinished", ({ encodedDataLength }) => {
    files++
    bytes += encodedDataLength
  })
  await page.goto(`${address}?christmas=${christmas}`)
  await page.locator("#status").waitFor({ state: "hidden", timeout: 120_000 })
  const season = christmas === "on" ? " at Christmas" : ""
  starts[`start${season}`] = {
    "ready after, seconds": await page.evaluate(() => performance.now() / 1000),
    files,
    "downloaded, KB": bytes / 1024,
    "longest freeze, ms": (await tallyOf(page)).longest,
  }
  views[`island${season}`] = await measure(page)
  await page.getByRole("button", { name: "Buildings" }).click()
  await page.getByRole("dialog").getByRole("button", { name: "Night Club", exact: true }).click()
  await page.getByRole("button", { name: "Back to the island" }).waitFor()
  await page.waitForLoadState("networkidle")
  views[`Night Club${season}`] = await measure(page)
  await context.close()
}
await browser.close()

const round = (value: number) => (value < 10 ? Math.round(value * 10) / 10 : Math.round(value))
const shown = (rows: Record<string, Record<string, number>>) =>
  Object.fromEntries(
    Object.entries(rows).map(([row, cells]) => [
      row,
      Object.fromEntries(Object.entries(cells).map(([name, value]) => [name, round(value)])),
    ]),
  )
console.log("Starting, on a slow mobile network:")
console.table(shown(starts))
console.log("Each picture:")
const names = Object.keys(HEALTHY) as (keyof Measures)[]
console.table(
  shown(
    Object.fromEntries(
      names.map((name) => [
        name,
        {
          ...Object.fromEntries(Object.entries(views).map(([view, cells]) => [view, cells[name]])),
          healthy: HEALTHY[name],
        },
      ]),
    ),
  ),
)
for (const [view, cells] of Object.entries(views))
  for (const name of names.filter((each) => cells[each] > HEALTHY[each]))
    console.log(`Over what is healthy: ${view}, ${name}: ${round(cells[name])} (${HEALTHY[name]})`)
process.exit(0) // the server would keep it waiting

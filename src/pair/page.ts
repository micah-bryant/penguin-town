// A page to try out whether two phones on the same Wi-Fi find each other. It isn't part of the game.
import "./page.css"
import { encode } from "uqr"
import { createButton } from "../ui/button"
import { CodeError } from "./code"
import { invite, join, type Side } from "./connect"
import { handOver, waitForReply } from "./handover"

const TOO_LONG_MS = 20_000
const PINGS = 10

const main = document.querySelector("main")!
const log = document.querySelector("#log")!
const startedAt = performance.now()

/** Writes down what happened and when, without any addresses, so that it can be shared. */
function note(text: string) {
  log.textContent += `${((performance.now() - startedAt) / 1000).toFixed(1)}s  ${text}\n`
}

function say(text: string) {
  const line = document.createElement("p")
  line.textContent = text
  main.append(line)
  return line
}

function drawQr(text: string) {
  const { data, size } = encode(text, { ecc: "L", border: 3 })
  const canvas = document.createElement("canvas")
  canvas.width = canvas.height = size
  canvas.setAttribute("role", "img")
  canvas.setAttribute("aria-label", "QR code")
  const pen = canvas.getContext("2d")!
  pen.fillStyle = "#fff"
  pen.fillRect(0, 0, size, size)
  pen.fillStyle = "#000"
  for (const [y, row] of data.entries()) for (const [x, dark] of row.entries()) if (dark) pen.fillRect(x, y, 1, 1)
  return canvas
}

/** Text to copy, also where the browser doesn't give pages access to the clipboard. */
function createCopyBox(label: string, text: string) {
  const box = document.createElement("textarea")
  box.readOnly = true
  box.value = text
  box.setAttribute("aria-label", label)
  box.addEventListener("focus", () => box.select())
  const button = createButton(`Copy ${label}`, async () => {
    box.focus()
    try {
      await navigator.clipboard.writeText(text)
      button.textContent = "Copied"
    } catch {
      button.textContent = "Press and hold the text to copy it"
    }
  })
  return [box, button]
}

const linkWith = (kind: "join" | "reply", code: string) => `${location.origin}${location.pathname}#${kind}=${code}`

/** Says when the devices have found each other, and measures how long a message takes there and back. */
function watch({ connection, channel }: Side) {
  const status = say("Not connected yet.")
  status.setAttribute("role", "status")
  let slow: ReturnType<typeof setTimeout> | undefined
  connection.addEventListener("iceconnectionstatechange", () => {
    note(`connection: ${connection.iceConnectionState}`)
    if (connection.iceConnectionState === "disconnected") status.textContent = "The connection is interrupted."
  })
  const times: number[] = []
  let sentAt = 0
  const ping = () => {
    sentAt = performance.now()
    channel.send("ping")
  }
  channel.addEventListener("open", () => {
    clearTimeout(slow)
    note("open")
    status.textContent = "Connected!"
    ping()
  })
  channel.addEventListener("message", ({ data }) => {
    if (data === "ping") return channel.send("pong")
    if (data !== "pong") return
    times.push(performance.now() - sentAt)
    if (times.length < PINGS) return ping()
    const typical = times.toSorted((a, b) => a - b)[PINGS / 2]!
    note(`there and back: ${typical.toFixed(0)} ms`)
    status.textContent = `Connected! A move takes about ${Math.max(1, Math.round(typical / 2))} ms.`
  })
  channel.addEventListener("close", () => {
    note("closed")
    status.textContent = "The other device has left."
  })
  return {
    expectSoon() {
      status.textContent = "Connecting…"
      slow = setTimeout(() => {
        note("gave up waiting")
        status.textContent = "They can't find each other. Are both on the same Wi-Fi, and not on a guest network?"
      }, TOO_LONG_MS)
    },
  }
}

/** Runs a step, and shows what went wrong if it fails. */
async function attempt(step: () => Promise<void>) {
  try {
    await step()
  } catch (error) {
    note(`failed: ${String(error)}`)
    say(error instanceof CodeError ? error.message : "That didn't work. Reload the page to start again.")
  }
}

async function startInvite() {
  const side = await invite()
  note(`invitation ready, ${side.code.length} characters`)
  const link = linkWith("join", side.code)
  say("1. Scan this with the other phone's normal camera app, or send it the link.")
  main.append(drawQr(link), ...createCopyBox("link", link))
  say("2. Then scan the code that appears there with this phone's camera app, and come back to this tab.")
  say("No luck? Paste the reply here instead.")
  const input = document.createElement("textarea")
  input.setAttribute("aria-label", "Reply")
  const { expectSoon } = watch(side)
  let accepted = false
  const accept = (text: string, how: string) =>
    attempt(async () => {
      if (accepted) return
      await side.accept(text.trim().replace(/^.*#reply=/, ""))
      accepted = true
      note(`reply accepted, ${how}`)
      expectSoon()
    })
  main.append(
    input,
    createButton("Connect", () => void accept(input.value, "pasted")),
  )
  waitForReply((reply) => void accept(reply, "scanned"))
}

async function startJoin(invitation: string) {
  const side = await join(invitation)
  note(`reply ready, ${side.code.length} characters`)
  const link = linkWith("reply", side.code)
  say("Scan this with the first phone's camera app, or send it back. Keep this page open.")
  main.append(drawQr(link), ...createCopyBox("reply", link))
  watch(side)
}

async function passReplyOn(reply: string) {
  const taken = await handOver(reply)
  note(taken ? "reply taken by the other tab" : "reply not taken yet")
  say(
    taken
      ? "Done. Go back to the tab you came from."
      : "Now go back to the tab with the invitation. If nothing happens there, copy this reply and paste it there.",
  )
  if (!taken) main.append(...createCopyBox("reply", reply))
}

function start() {
  note(navigator.userAgent)
  document.addEventListener("visibilitychange", () => note(`page ${document.visibilityState}`))
  window.addEventListener("hashchange", () => location.reload())
  document.querySelector("#copy-log")!.addEventListener("click", () => {
    document.querySelector("#report")!.replaceChildren(...createCopyBox("report", log.textContent ?? ""))
  })

  const [kind, code = ""] = location.hash.slice(1).split("=")
  if (kind === "reply") return void attempt(() => passReplyOn(code))
  const isGuest = kind === "join"
  say(
    isGuest
      ? "Somebody on your Wi-Fi invites you to play. Your devices will connect directly to each other."
      : "Try out whether two phones on the same Wi-Fi can play together. Nothing leaves your network.",
  )
  const button = createButton(isGuest ? "Join" : "Invite a friend", () => {
    button.remove()
    void attempt(() => (isGuest ? startJoin(code) : startInvite()))
  })
  main.append(button)
}

start()

// The steps that pair two phones on the same Wi-Fi, shown in the game: one phone invites, the other replies.
import { type GameName, GAMES } from "../sim/rooms"
import { createButton } from "../ui/button"
import { CodeError, readCode } from "./code"
import { invite, join, type Side } from "./connect"
import { waitForReply } from "./handover"
import { collectReply, newSecret, offerReply } from "./mailbox"
import { MAILBOX } from "./mailboxAddress"
import { createCopyBox, drawQr, replyLink } from "./pieces"

/** How long the phones may take to find each other once both codes are scanned. */
const TOO_LONG_MS = 20_000
/** How long the reply may take through the mailbox before it is shown, to be scanned. */
const UNTAKEN_MS = 8000

export interface Pairing {
  /** Shows the steps. */
  element: HTMLElement
  /** Resolves once the phones can send each other messages. */
  connected: Promise<Side>
  /** Gives up, or ends the connection. */
  stop(): void
}

/** Where the steps go, and what to say when one fails. */
function createSteps() {
  const element = document.createElement("div")
  element.className = "pairing"
  element.setAttribute("aria-live", "polite") // each step is read out as it shows
  element.tabIndex = -1 // keeps the keyboard when a step with buttons is over
  const say = (text: string) => {
    const line = document.createElement("p")
    line.textContent = text
    element.append(line)
    return line
  }
  /** Makes room for the next step. */
  const clear = () => {
    const hadKeyboard = element.contains(document.activeElement)
    element.replaceChildren()
    if (hadKeyboard) element.focus()
  }
  say("Getting ready…")
  /** Runs a step, and says what went wrong if it fails. */
  const attempt = async <T>(step: () => Promise<T>) => {
    try {
      return await step()
    } catch (error) {
      say(error instanceof CodeError ? error.message : "That didn't work. Cancel and try again.")
      throw error
    }
  }
  return { element, say, clear, attempt }
}

/** Resolves once the channel opens. */
const opened = (side: Side) =>
  new Promise<Side>((resolve) => {
    if (side.channel.readyState === "open") resolve(side)
    else side.channel.addEventListener("open", () => resolve(side), { once: true })
  })

/** Invites another phone to play `game`, with a code to scan or a link to send. */
export function startInvite(game: GameName): Pairing {
  const { element, say, clear, attempt } = createSteps()
  const asking = new AbortController()
  let stopWaiting: (() => void) | undefined
  let hasStopped = false
  let slow: ReturnType<typeof setTimeout> | undefined
  const invited = attempt(invite)
  const connected = invited.then(async (side) => {
    clear()
    const secret = newSecret()
    const key = secret ? `&key=${secret}` : ""
    const link = `${location.origin}${location.pathname}#game=${game}&join=${side.code}${key}`
    say(`${secret ? "" : "1. "}Scan this with the other phone's camera, or send it the link.`)
    element.append(drawQr(link), ...createCopyBox("link", link))
    if (secret)
      say("If the other phone shows a code, scan it with this phone's camera and come back.").className = "aside"
    else say("2. Then scan the code it shows with this phone's camera, and come back.")
    const byHand = document.createElement("details")
    const summary = document.createElement("summary")
    summary.textContent = "No camera? Paste the reply"
    const input = document.createElement("textarea")
    input.setAttribute("aria-label", "Reply")
    let isAccepted = false
    const accept = (text: string) =>
      void attempt(async () => {
        if (isAccepted) return
        isAccepted = true
        try {
          await side.accept(text.trim().replace(/^.*#reply=/, ""))
        } catch (error) {
          isAccepted = false // so that another reply can be pasted
          throw error
        }
        stopWaiting?.()
        asking.abort()
        // An invitation takes one reply, so nobody should go on scanning this one.
        clear()
        say("Connecting…")
        slow = setTimeout(() => {
          say("They can't find each other. Are both phones on the same Wi-Fi, and not on a guest network?")
          say("Press Cancel, then invite the other phone again.")
        }, TOO_LONG_MS)
      }).catch(() => {}) // already said
    byHand.append(
      summary,
      input,
      createButton("Connect", () => accept(input.value)),
    )
    element.append(byHand)
    if (!hasStopped) stopWaiting = waitForReply(accept) // a reply now would be for another invitation
    if (secret)
      void collectReply(secret, asking.signal, (reply) => {
        readCode(reply, "answer") // anything else is left out without a word
        accept(reply)
      }).catch(() => {}) // the reply can still be scanned
    await opened(side)
    clearTimeout(slow)
    return side
  })
  return {
    element,
    connected,
    stop() {
      hasStopped = true
      stopWaiting?.()
      asking.abort()
      clearTimeout(slow)
      void invited.then(
        ({ connection }) => connection.close(),
        () => {},
      )
    },
  }
}

/**
 * Answers an invitation from the link in it. If the link has a secret, the reply goes through the mailbox once the
 * player presses Play, and is shown for the first phone to scan if that takes too long.
 */
export function startJoin(game: GameName, code: string, fromLink?: string): Pairing {
  const { element, say, clear, attempt } = createSteps()
  const secret = MAILBOX ? fromLink : undefined
  const asking = new AbortController()
  let slow: ReturnType<typeof setTimeout> | undefined
  /** Opening the link alone sends nothing, as a message app may do that too, to show what is behind it. */
  const agreed = () =>
    new Promise<void>((resolve) => {
      clear()
      const invitation = say(`Another phone invites you to play ${GAMES[game]}.`)
      invitation.id = "invitation"
      const play = createButton("Play", () => {
        clear()
        say("Connecting to the other phone. Keep this page open.")
        resolve()
      })
      play.className = "primary"
      play.autofocus = true
      play.setAttribute("aria-describedby", invitation.id) // read out along with the button
      element.append(play)
    })
  const joined = attempt(async () => {
    readCode(code, "offer") // a broken one is better found out before Play
    if (secret) await agreed()
    return join(code)
  })
  const connected = joined.then(async (side) => {
    const showReply = () => {
      clear()
      const link = replyLink(side.code)
      say("Scan this with the first phone's camera, or send it this reply. Keep this page open.")
      element.append(drawQr(link), ...createCopyBox("reply", link))
      say("Waiting for the other phone…")
    }
    if (secret) {
      void offerReply(secret, side.code, asking.signal).catch(() => {}) // the reply is shown soon
      slow = setTimeout(showReply, UNTAKEN_MS)
    } else showReply()
    await opened(side)
    clearTimeout(slow)
    asking.abort()
    return side
  })
  return {
    element,
    connected,
    stop() {
      asking.abort()
      clearTimeout(slow)
      void joined.then(
        ({ connection }) => connection.close(),
        () => {},
      )
    },
  }
}

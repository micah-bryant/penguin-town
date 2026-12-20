// The page that the reply's QR code opens on the phone that sent the invitation: it hands the reply to the game.
import "./reply.css"
import { CodeError, readCode } from "./code"
import { handOver } from "./handover"
import { createCopyBox } from "./pieces"

const main = document.querySelector("main")!

function say(text: string) {
  const line = document.createElement("p")
  line.textContent = text
  main.append(line)
}

async function passReplyOn(reply: string) {
  readCode(reply, "answer") // a broken one is better found out here, where it can be scanned again
  const taken = await handOver(reply).catch(() => false) // the browser may not allow storage
  say(
    taken
      ? "Done. Go back to the game."
      : "Now go back to the game. If nothing happens there, copy this reply and paste it there.",
  )
  if (!taken) main.append(...createCopyBox("reply", reply))
}

const [kind, code = ""] = location.hash.slice(1).split("=")
if (kind !== "reply") say("This page passes on a reply from another phone. Open Penguin Town to play.")
else
  passReplyOn(code).catch((error: unknown) =>
    say(error instanceof CodeError ? error.message : "That didn't work. Scan the code again."),
  )

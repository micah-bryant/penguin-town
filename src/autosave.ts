import { readSave, writeSave } from "./sim/save"
import type { Island } from "./sim/state"

// Every project on micah-bryant.github.io shares one storage area, hence the prefix.
const KEY = "penguin-tycoon:island"
const EVERY_MS = 10_000

/** Restores the last island kept in this browser, then keeps saving this one. */
export function startAutosave(island: Island, notify: (message: string) => void): { saveNow(): void } {
  let stopped = false
  const stop = (message: string) => {
    if (!stopped) notify(message)
    stopped = true
  }

  const saveNow = () => {
    if (stopped) return
    try {
      localStorage.setItem(KEY, writeSave(island))
    } catch {
      stop("This browser won't keep your island. Use the Island menu to download it before you leave.")
    }
  }

  try {
    const saved = localStorage.getItem(KEY)
    if (saved !== null) island.load(readSave(saved))
  } catch (error) {
    console.warn(error)
    notify("Your last island couldn't be opened, so this is a new one.")
  }

  // The newest tab wins: opening one tells older tabs to stop, so they can't overwrite it.
  const tabs = new BroadcastChannel(KEY)
  tabs.addEventListener("message", () => {
    stop("Your island is now open in another tab, so this one has stopped saving.")
  })
  tabs.postMessage("opened")
  saveNow()
  setInterval(saveNow, EVERY_MS)
  // Phones close background tabs without warning, so this may be the last chance.
  document.addEventListener("visibilitychange", () => {
    if (document.visibilityState === "hidden") saveNow()
  })
  window.addEventListener("pagehide", saveNow)
  return { saveNow }
}

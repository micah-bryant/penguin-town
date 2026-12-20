import { readSave, writeSave } from "./sim/save"
import type { Island } from "./sim/state"

// Every project on micah-bryant.github.io shares one storage area, hence the prefix.
const KEY = "penguin-tycoon:island"
const UNREADABLE_KEY = "penguin-tycoon:unreadable"

/**
 * Restores the last island kept in this browser, then saves this one at every change.
 * With several tabs open only the newest one saves, so they don't overwrite each other.
 * `takeOver` makes this tab the one that saves.
 */
export function startAutosave(island: Island, notify: (message: string) => void): { takeOver(): void } {
  let replaced = false
  let warned = false

  const save = () => {
    if (replaced) return
    try {
      localStorage.setItem(KEY, writeSave(island.objects))
    } catch {
      if (!warned) notify("This browser won't keep your island. Use the Island menu to download it before you leave.")
      warned = true
    }
  }

  const tabs = new BroadcastChannel(KEY)
  tabs.addEventListener("message", () => {
    if (!replaced)
      notify("Your island is now open in another tab, so this one has stopped saving. Reload to carry on here.")
    replaced = true
  })
  const takeOver = () => {
    replaced = false
    tabs.postMessage("taken over")
  }

  restore(island, notify)
  takeOver()
  save()
  island.onChange(save)
  return { takeOver }
}

function restore(island: Island, notify: (message: string) => void) {
  let saved: string | null = null
  try {
    saved = localStorage.getItem(KEY)
    if (saved !== null) island.load(readSave(saved))
  } catch (error) {
    console.warn(error)
    notify("Your last island couldn't be opened, so this is a new one.")
    // The new island is about to take its place, so keep it somewhere a fixed version can find it.
    try {
      if (saved !== null) localStorage.setItem(UNREADABLE_KEY, saved)
    } catch {
      // No room for a copy. Playing on matters more.
    }
  }
}

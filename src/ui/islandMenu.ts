import { FREE_BUILD_COINS } from "../sim/economy"
import { MAX_SAVE_BYTES, readSave, type SavedIsland, SaveError } from "../sim/save"
import { createButton } from "./button"
import { formatCoins } from "./format"

interface Actions {
  /** The text of a save file for the island as it is now. */
  getSave(): string
  onUpload(saved: SavedIsland): void
  onNewIsland(): void
  onFreeBuild(): void
}

function download(text: string) {
  const link = document.createElement("a")
  link.href = URL.createObjectURL(new Blob([text], { type: "application/json" }))
  link.download = `penguin-island-${new Date().toLocaleDateString("sv")}.json` // Swedish dates are year-month-day
  link.click()
  setTimeout(() => URL.revokeObjectURL(link.href), 60_000) // some browsers start reading late
}

async function readFile(file: File): Promise<SavedIsland> {
  if (file.size > MAX_SAVE_BYTES) throw new SaveError("This isn't a Penguin Tycoon save file.")
  return readSave(await file.text())
}

/** Save files, starting over and free coins. Returns a function that opens the menu. */
export function createIslandMenu({ getSave, onUpload, onNewIsland, onFreeBuild }: Actions): () => void {
  const dialog = document.createElement("dialog")
  dialog.className = "panel island-menu"
  // The game listens for keys on the window, and must not react to the ones pressed in here.
  dialog.tabIndex = -1
  dialog.addEventListener("keydown", (event) => event.stopPropagation())
  const title = document.createElement("h2")
  title.id = "island-menu-title"
  title.textContent = "Your island"
  dialog.setAttribute("aria-labelledby", title.id)
  const text = document.createElement("p")
  const problem = document.createElement("p")
  problem.className = "problem"
  problem.setAttribute("role", "alert")

  const file = document.createElement("input")
  file.type = "file"
  file.accept = ".json,application/json"
  file.hidden = true
  file.addEventListener("change", async () => {
    const chosen = file.files?.[0]
    file.value = "" // so choosing the same file again still counts as a change
    if (!chosen) return
    try {
      onUpload(await readFile(chosen))
      dialog.close()
    } catch (error) {
      problem.textContent = error instanceof SaveError ? error.message : "That file couldn't be read."
    }
  })

  const choices = document.createElement("div")
  choices.className = "actions"
  choices.append(
    createButton("Download save", () => download(getSave())),
    createButton("Upload save", () => file.click()),
    createButton("New island", () => show("confirm")),
    createButton(`Free build: get ${formatCoins(FREE_BUILD_COINS)} coins`, () => {
      onFreeBuild()
      dialog.close()
    }),
    createButton("Close", () => dialog.close()),
  )
  const confirm = document.createElement("div")
  confirm.className = "actions"
  confirm.append(
    createButton("Erase and start over", () => {
      onNewIsland()
      dialog.close()
    }),
    createButton("Keep my island", () => show("choices")),
  )

  function show(step: "choices" | "confirm") {
    choices.hidden = step !== "choices"
    confirm.hidden = step !== "confirm"
    problem.textContent = ""
    text.textContent =
      step === "choices"
        ? "It saves itself in this browser. Download a copy as a backup or to play on another device. Uploading one replaces the island you have now."
        : "Start a new island? Everything on this one is lost unless you downloaded it."
  }

  dialog.append(title, text, problem, choices, confirm, file)
  document.body.append(dialog)
  return () => {
    show("choices")
    dialog.showModal()
  }
}

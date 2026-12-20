import { FREE_BUILD_COINS } from "../sim/economy"
import { MAX_SAVE_BYTES, readSave, type SavedIsland, SaveError } from "../sim/save"
import { createButton } from "./button"
import { createDialog } from "./dialog"
import { formatCoins } from "./format"

interface Actions {
  /** The text of a save file for the island as it is now. */
  getSave(): string
  onUpload(saved: SavedIsland): void
  onNewIsland(): void
  onClassicLayout(): void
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

/** Save files, starting over, a ready-made island and free coins. Returns a function that opens the menu. */
export function createIslandMenu(actions: Actions): () => void {
  const { dialog, title } = createDialog("panel island-menu", "island-menu-title")
  title.textContent = "Your island"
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
      actions.onUpload(await readFile(chosen))
      dialog.close()
    } catch (error) {
      problem.textContent = error instanceof SaveError ? error.message : "That file couldn't be read."
    }
  })

  const choices = document.createElement("div")
  choices.className = "actions"
  choices.append(
    createButton("Download save", () => download(actions.getSave())),
    createButton("Upload save", () => file.click()),
    createButton("New island", () => ask("Start a new island?", "Erase and start over", actions.onNewIsland)),
    createButton("Classic layout: place every building", () =>
      ask("Put every building where it stood in the original game?", "Replace my island", actions.onClassicLayout),
    ),
    createButton(`Free build: get ${formatCoins(FREE_BUILD_COINS)} coins`, () => {
      actions.onFreeBuild()
      dialog.close()
    }),
    createButton("Close", () => dialog.close()),
  )
  const confirm = document.createElement("div")
  confirm.className = "actions"

  function showChoices() {
    choices.hidden = false
    confirm.hidden = true
    text.textContent =
      "It saves itself in this browser. Download a copy as a backup or to play on another device. Uploading one replaces the island you have now."
  }

  /** Checks with the player before something that erases the island. */
  function ask(question: string, answer: string, action: () => void) {
    choices.hidden = true
    confirm.hidden = false
    problem.textContent = ""
    text.textContent = `${question} Everything on this island is lost unless you downloaded it.`
    confirm.replaceChildren(
      createButton(answer, () => {
        action()
        dialog.close()
      }),
      createButton("Keep my island", showChoices),
    )
  }

  dialog.append(title, text, problem, choices, confirm, file)
  return () => {
    problem.textContent = ""
    showChoices()
    dialog.showModal()
  }
}

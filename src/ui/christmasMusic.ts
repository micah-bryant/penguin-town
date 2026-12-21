import { type ChristmasMusic, SONGS } from "../music/christmas"
import { createButton } from "./button"

function createLink(text: string, address: string) {
  const link = document.createElement("a")
  link.href = address
  link.textContent = text
  link.target = "_blank"
  link.rel = "noopener"
  return link
}

/** Who played each song and under which license, which the licenses ask for. */
export function createMusicCredits(): HTMLElement {
  const credits = document.createElement("details")
  const heading = document.createElement("summary")
  heading.textContent = "Christmas music"
  const list = document.createElement("ul")
  for (const { title, license, source } of SONGS) {
    const item = document.createElement("li")
    item.append(
      createLink(`“${title}”`, source),
      " by Kevin MacLeod (",
      createLink("incompetech.com", "https://incompetech.com"),
      "), ",
      createLink(license.name, license.address),
    )
    list.append(item)
  }
  const changes = document.createElement("p")
  changes.textContent = "Changed to be equally loud and quicker to download."
  credits.append(heading, list, changes)
  return credits
}

/** Makes "Mute music" buttons, for the island and for rooms. Each shows whether the music is muted right now. */
export function createMuteButtons(music: ChristmasMusic): () => HTMLButtonElement {
  const buttons: HTMLButtonElement[] = []
  const show = () => buttons.forEach((button) => button.setAttribute("aria-pressed", String(music.muted)))
  return () => {
    const button = createButton("Mute music", () => {
      music.setMuted(!music.muted)
      show()
    })
    buttons.push(button)
    show()
    return button
  }
}

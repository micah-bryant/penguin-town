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

/**
 * Makes the music's controls, for the island and for rooms: a "Mute music" button and a volume slider. Every copy
 * shows what the music is set to right now, whichever copy was changed.
 */
export function createMusicControls(music: ChristmasMusic): () => HTMLElement {
  const shown: { button: HTMLButtonElement; slider: HTMLInputElement }[] = []
  const show = () => {
    for (const { button, slider } of shown) {
      button.setAttribute("aria-pressed", String(music.muted))
      slider.value = String(Math.round(music.volume * 100))
      slider.setAttribute("aria-valuetext", `${slider.value}%`)
    }
  }
  return () => {
    const button = createButton("Mute music", () => {
      music.setMuted(!music.muted)
      show()
    })
    const slider = document.createElement("input")
    Object.assign(slider, { type: "range", min: "0", max: "100", step: "5" })
    slider.setAttribute("aria-label", "Music volume")
    slider.addEventListener("input", () => {
      music.setVolume(Number(slider.value) / 100)
      show()
    })
    const controls = document.createElement("div")
    controls.className = "music"
    controls.append(button, slider)
    shown.push({ button, slider })
    show()
    return controls
  }
}

// What the pages that pair two phones show: a QR code to scan, and text to copy where scanning doesn't work.
import { encode } from "uqr"
import { createButton } from "../ui/button"

export function drawQr(text: string) {
  const { data, size } = encode(text, { ecc: "L", border: 3 })
  const canvas = document.createElement("canvas")
  canvas.width = canvas.height = size
  canvas.className = "qr"
  canvas.setAttribute("role", "img")
  canvas.setAttribute("aria-label", "QR code")
  const pen = canvas.getContext("2d")!
  pen.fillStyle = "#fff"
  pen.fillRect(0, 0, size, size)
  pen.fillStyle = "#000"
  for (const [y, row] of data.entries()) for (const [x, dark] of row.entries()) if (dark) pen.fillRect(x, y, 1, 1)
  return canvas
}

/**
 * A button that copies text. Where the browser doesn't give pages the clipboard, the text shows instead, to copy by
 * hand.
 */
export function createCopyBox(label: string, text: string) {
  const box = document.createElement("textarea")
  box.readOnly = true
  box.hidden = true
  box.value = text
  box.setAttribute("aria-label", label)
  box.addEventListener("focus", () => box.select())
  const button = createButton(`Copy the ${label}`, async () => {
    try {
      await navigator.clipboard.writeText(text)
      button.textContent = "Copied"
    } catch {
      box.hidden = false
      box.focus()
      button.textContent = "Press and hold the text to copy it"
    }
  })
  return [box, button]
}

/** Where a reply goes: a small page that hands it to the waiting game, in place of a second copy of the island. */
export const replyLink = (code: string) => new URL(`pair.html#reply=${code}`, location.href).href

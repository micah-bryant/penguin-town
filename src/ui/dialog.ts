/**
 * An empty dialog on the page, and the heading that names it.
 * The caller fills in the heading and puts it in the dialog.
 */
export function createDialog(className: string, titleId: string) {
  const dialog = document.createElement("dialog")
  dialog.className = className
  // The game listens for keys on the window, and must not react to the ones pressed in here.
  dialog.tabIndex = -1
  dialog.addEventListener("keydown", (event) => event.stopPropagation())
  const title = document.createElement("h2")
  title.id = titleId
  dialog.setAttribute("aria-labelledby", titleId)
  document.body.append(dialog)
  return { dialog, title }
}

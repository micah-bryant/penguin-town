// Scanning the reply with a phone's own camera opens it in a new tab. This passes it on to the tab that waits for it.
// It goes through storage and not as a message, because a paused tab would miss a message.

// Every project on micah-bryant.github.io shares one storage area, hence the prefix.
const KEY = "penguin-town:reply"
const PATIENCE_MS = 3000

/** Calls `onReply` once, when another tab hands over a reply. Returns a function that stops waiting. */
export function waitForReply(onReply: (reply: string) => void): () => void {
  localStorage.removeItem(KEY) // left over from another time
  const stop = new AbortController()
  const look = () => {
    const reply = localStorage.getItem(KEY)
    if (reply === null || stop.signal.aborted) return
    stop.abort()
    localStorage.removeItem(KEY) // which tells the other tab that it arrived
    onReply(reply)
  }
  window.addEventListener("storage", look, { signal: stop.signal })
  // A tab that was paused in the background finds it on coming back.
  document.addEventListener("visibilitychange", look, { signal: stop.signal })
  window.addEventListener("focus", look, { signal: stop.signal })
  return () => stop.abort()
}

/** Hands a reply to the waiting tab. Resolves to whether it was taken right away. */
export async function handOver(reply: string): Promise<boolean> {
  localStorage.setItem(KEY, reply)
  return new Promise((resolve) => {
    const timer = setTimeout(() => resolve(false), PATIENCE_MS)
    window.addEventListener("storage", ({ key, newValue }) => {
      if (key !== KEY || newValue !== null) return
      clearTimeout(timer)
      resolve(true)
    })
  })
}

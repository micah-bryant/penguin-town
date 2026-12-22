import { afterEach, beforeEach, expect, test, vi } from "vitest"
import { persistently } from "../../src/render/assets"

vi.mock("../../src/christmas", () => ({ CHRISTMAS: false })) // which reads the page's address
beforeEach(() => void vi.useFakeTimers())
afterEach(() => void vi.useRealTimers())

test("a file that fails to download for a moment is fetched again", async () => {
  const fetchIt = vi.fn<() => Promise<string>>().mockRejectedValueOnce(new Error("503")).mockResolvedValue("the Dojo")
  const file = persistently(fetchIt)
  await vi.runAllTimersAsync()
  await expect(file).resolves.toBe("the Dojo")
  expect(fetchIt).toHaveBeenCalledTimes(2)
})

test("a file that never comes is given up in the end, with what went wrong", async () => {
  const fetchIt = vi.fn<() => Promise<string>>().mockRejectedValue(new Error("no connection"))
  const failed = expect(persistently(fetchIt)).rejects.toThrow("no connection")
  await vi.runAllTimersAsync()
  await failed
  expect(fetchIt).toHaveBeenCalledTimes(3)
})

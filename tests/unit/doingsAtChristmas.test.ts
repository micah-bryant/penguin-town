import { vi } from "vitest"

// What penguins do out there, also at what stands on the island only at Christmas.

vi.mock("../../src/christmas", () => ({ CHRISTMAS: true }))
await import("./doings.test")

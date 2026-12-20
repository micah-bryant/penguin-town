import { defineConfig } from "@playwright/test"

// Set BASE_URL to test a deployed copy instead of the local build.
const deployed = process.env.BASE_URL
const url = deployed ?? "http://localhost:4173/penguin-tycoon/"

export default defineConfig({
  testDir: "tests/e2e",
  forbidOnly: true,
  // Software rendering is CPU-heavy; more workers only slow each other down.
  workers: 2,
  timeout: 60_000,
  use: {
    baseURL: url,
    viewport: { width: 1280, height: 720 },
    trace: "retain-on-failure",
    contextOptions: { reducedMotion: "reduce" }, // the camera stops at once instead of gliding
    launchOptions: { args: ["--enable-unsafe-swiftshader"] },
  },
  webServer: deployed ? undefined : { command: "npm run preview -- --port 4173 --strictPort", url },
})

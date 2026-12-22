import { defineConfig, devices } from "@playwright/test"

// Set BASE_URL to test a deployed copy instead of the local build; an empty one means the local build.
const deployed = process.env.BASE_URL || undefined
const url = deployed ?? "http://localhost:4173/penguin-town/"

export default defineConfig({
  testDir: "tests/e2e",
  forbidOnly: true,
  // Software rendering is CPU-heavy; more workers only slow each other down.
  workers: process.env.CI ? 2 : 3,
  fullyParallel: true,
  reporter: "list", // each test's time, on GitHub too, where the default shows only dots
  // Only for a page that hangs: machines without a graphics chip, as GitHub's are, take seconds to draw one picture.
  timeout: 300_000,
  expect: { timeout: 60_000 },
  use: {
    baseURL: url,
    trace: "retain-on-failure",
    contextOptions: { reducedMotion: "reduce" }, // the camera stops at once instead of gliding
    launchOptions: { args: ["--enable-unsafe-swiftshader"] },
  },
  projects: [
    { name: "desktop", testIgnore: /touch/, use: { viewport: { width: 1280, height: 720 } } },
    // Drawn at normal sharpness: these tests are about touch and layout, and it is far quicker.
    { name: "phone", testMatch: /touch/, use: { ...devices["Pixel 7"], deviceScaleFactor: 1 } },
  ],
  webServer: deployed ? undefined : { command: "npm run preview -- --port 4173 --strictPort", url },
})

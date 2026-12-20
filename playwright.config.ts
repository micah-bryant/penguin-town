import { defineConfig } from "@playwright/test"

const url = "http://localhost:4173/penguin-tycoon/"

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
    launchOptions: { args: ["--enable-unsafe-swiftshader"] },
  },
  webServer: { command: "npm run preview -- --port 4173 --strictPort", url },
})

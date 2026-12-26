import { defineConfig } from "vitest/config"
import { MAILBOX } from "./src/pair/mailboxAddress.ts"

// Everything the game needs is served from its own origin, so nothing else is allowed, except the
// mailbox through which two phones find each other.
const CSP = [
  "default-src 'none'",
  "script-src 'self' 'wasm-unsafe-eval'", // WebAssembly unpacks the rooms, which is not an eval of script
  "style-src 'self'",
  "img-src 'self' data: blob:",
  `connect-src 'self' ${MAILBOX}`,
  "media-src 'self'",
  "frame-src 'self'", // A Dark Room, which brings its own policy
  "base-uri 'none'",
  "form-action 'none'",
].join("; ")

export default defineConfig({
  // Project site: https://micah-bryant.github.io/penguin-town/
  base: "/penguin-town/",
  plugins: [
    {
      // Build only: the dev server injects inline styles that this policy would block.
      name: "content-security-policy",
      apply: "build",
      transformIndexHtml: () => [
        {
          tag: "meta",
          attrs: { "http-equiv": "Content-Security-Policy", content: CSP },
          injectTo: "head-prepend",
        },
      ],
    },
  ],
  // Three.js alone is larger than Vite's default warning limit.
  // Models stay files: the policy above doesn't allow fetching inlined ones.
  build: {
    chunkSizeWarningLimit: 900,
    assetsInlineLimit: 0,
    rolldownOptions: { input: ["index.html", "pair.html"] },
  },
  // A Dark Room's page has no origin in its sandbox, and fetches its sounds as another site would. GitHub Pages allows it.
  server: { cors: true },
  preview: { cors: true },
  // The longest take several seconds. The limit is only for one that never ends, not for a busy computer.
  test: { include: ["tests/unit/**/*.test.ts"], testTimeout: 120_000 },
})

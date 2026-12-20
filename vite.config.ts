import { defineConfig } from "vitest/config"

// Everything the game needs is served from its own origin, so nothing else is allowed.
const CSP = [
  "default-src 'none'",
  "script-src 'self'",
  "style-src 'self'",
  "img-src 'self' data: blob:",
  "connect-src 'self'",
  "base-uri 'none'",
  "form-action 'none'",
].join("; ")

export default defineConfig({
  // Project site: https://micah-bryant.github.io/penguin-tycoon/
  base: "/penguin-tycoon/",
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
  build: { chunkSizeWarningLimit: 900 },
  test: { include: ["tests/unit/**/*.test.ts"] },
})

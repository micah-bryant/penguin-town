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
  test: { include: ["tests/unit/**/*.test.ts"] },
})

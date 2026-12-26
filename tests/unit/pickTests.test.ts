import { readdirSync } from "node:fs"
import { fileURLToPath } from "node:url"
import { expect, test } from "vitest"
import { PAGE, PARTS, pickTests, readProject } from "../../scripts/pickTests"

// A small made-up game, using the real parts' file names, so the rules are tested apart from today's imports.
const MADE_UP: Record<string, string> = {
  "src/main.ts": `import "./style.css"
import { createView } from "./render/scene"
import { createTown } from "./render/town"
import { createCoffeeCatch } from "./ui/coffeeCatch"
import { createChess } from "./ui/chess"
import { createVisits } from "./inside"
import { createStats } from "./ui/stats"`,
  "src/render/scene.ts": "",
  "src/render/town.ts": `import { ClockScreens } from "./clock"
import { createStats } from "../ui/stats"`,
  "src/render/clock.ts": "",
  "src/ui/coffeeCatch.ts": `import {
  CoffeeCatch,
} from "../sim/coffeeCatch"
export * from "./cartoon"`,
  "src/sim/coffeeCatch.ts": "",
  "src/ui/cartoon.ts": "",
  "src/ui/chess.ts": `import { createDialog } from "./dialog"`,
  "src/inside.ts": `const dialog = await import("./ui/dialog")`,
  "src/ui/dialog.ts": "",
  "src/ui/stats.ts": "",
  "src/ui/new.ts": "",
}
const readMadeUp = (file: string) => MADE_UP[file]
const ROOM_TESTS = [
  "arcade",
  "boardGames",
  "christmas",
  "darkRoom",
  "doorways",
  "downloads",
  "frostyFour",
  "inside",
  "mancala",
  "touch",
  "twoPhones",
]

test.each([
  ["a file only one part imports, over several lines and from ../", "src/sim/coffeeCatch.ts", ["arcade", "island"]],
  ["a file a part passes on with export *", "src/ui/cartoon.ts", ["arcade", "island"]],
  [
    "a file two parts import, one of them as the page runs",
    "src/ui/dialog.ts",
    [...new Set([...ROOM_TESTS, "boardGames", "twoPhones", "island"])].toSorted(),
  ],
  ["a room's model", "src/models/rooms/coffeeShop.glb", ROOM_TESTS],
  ["a room's decorations at Christmas", "src/models/holiday/rooms/coffeeShop.glb", ROOM_TESTS],
  ["a browser test", "tests/e2e/clock.spec.ts", ["clock"]],
  ["a unit test", "tests/unit/shapes.test.ts", []],
  ["a Blender script", "blender/models/igloo.py", []],
  ["notes", "README.md", []],
])("a change to %s runs only the tests it needs (%s)", (_, file, tests) => {
  expect(pickTests([file], readMadeUp)).toEqual(tests)
})

test.each([
  ["a file the shared code imports", "src/render/scene.ts"],
  ["a file the shared code imports, through a file of its own", "src/render/clock.ts"],
  ["a part's file that shared code also imports", "src/ui/stats.ts"],
  ["the page's start", "src/main.ts"],
  ["the styles", "src/style.css"],
  ["a building's model", "src/models/igloo.glb"],
  ["a building's decorations at Christmas", "src/models/holiday/igloo.glb"],
  ["a page", "index.html"],
  ["the packages", "package.json"],
  ["the browser tests' settings", "playwright.config.ts"],
  ["the browser tests' helpers", "tests/e2e/parts.ts"],
  ["this picker", "scripts/pickTests.ts"],
  ["the workflow", ".github/workflows/deploy.yml"],
  ["a new file that nothing imports yet", "src/ui/new.ts"],
  ["a file that was removed", "src/ui/gone.ts"],
])("a change to %s runs every browser test (%s)", (_, file) => {
  expect(pickTests([file], readMadeUp)).toBeUndefined()
})

test("a change to several files runs the tests each of them needs, or every test if one of them needs that", () => {
  expect(pickTests(["src/sim/coffeeCatch.ts", "tests/e2e/clock.spec.ts", "README.md"], readMadeUp)).toEqual([
    "arcade",
    "clock",
    "island",
  ])
  expect(pickTests(["src/sim/coffeeCatch.ts", "src/render/scene.ts"], readMadeUp)).toBeUndefined()
})

test("no change runs no browser test", () => {
  expect(pickTests([], readMadeUp)).toEqual([])
})

const top = fileURLToPath(new URL("../..", import.meta.url))
const read = readProject(top)

test("the page and every file and test the parts name exist, so a renamed one can't quietly drop out", () => {
  const specs = readdirSync(`${top}/tests/e2e`).map((name) => name.replace(".spec.ts", ""))
  expect(read(PAGE)).toBeDefined()
  for (const { files, tests } of PARTS) {
    for (const file of files) expect(read(file), file).toBeDefined()
    for (const name of tests) expect(specs, name).toContain(name)
  }
})

test("in the real game, a game's rules run its tests, and the camera or the clock runs every test", () => {
  expect(pickTests(["src/sim/coffeeCatch.ts"], read)).toEqual(["arcade", "island"])
  expect(pickTests(["src/render/scene.ts"], read)).toBeUndefined()
  expect(pickTests(["src/render/clock.ts"], read)).toBeUndefined() // drawn on buildings, so seen everywhere
})

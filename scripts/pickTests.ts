// Picks the browser tests a change needs, so a change to one game doesn't wait on the tests of all the others.
//   node scripts/pickTests.ts <changed file>...
// prints the test files to run, one a line: `tests/e2e` for all of them, or nothing when none are needed.
import { readFileSync } from "node:fs"
import { join, posix } from "node:path"
import { fileURLToPath } from "node:url"

/** Where the page starts. It sets up every part of the game. */
export const PAGE = "src/main.ts"
/** Every test that goes into a building's room. */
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
/**
 * Only loads the page. Every part of the game starts up with the page, and any error in the browser fails a test, so
 * this runs for any change to the game, whichever part it is in.
 */
const STARTS_UP = "island"

/**
 * The parts of the game that only some browser tests use: the files each part starts from, and those tests. A file
 * that only a part's files import belongs to that part too. Everything else the page runs is shared, as is a part's
 * file that shared code imports, and a change to it runs every test.
 */
export const PARTS: { files: string[]; tests: string[] }[] = [
  {
    files: [
      "src/ui/arcade.ts",
      "src/ui/coffeeCatch.ts",
      "src/ui/coldFeet.ts",
      "src/ui/fishingHole.ts",
      "src/ui/nutsAndGears.ts",
      "src/ui/snowInvaders.ts",
      "src/ui/starRun.ts",
    ],
    tests: ["arcade"],
  },
  { files: ["src/ui/chess.ts", "src/ui/checkers.ts"], tests: ["boardGames", "twoPhones"] },
  { files: ["src/ui/mancala.ts"], tests: ["mancala", "twoPhones"] },
  { files: ["src/ui/frostyFour.ts"], tests: ["frostyFour"] },
  { files: ["src/ui/darkRoom.ts"], tests: ["darkRoom"] },
  // pair.html, the page the second phone opens, starts at reply.ts.
  { files: ["src/ui/tableGame.ts", "src/pair/reply.ts"], tests: ["twoPhones"] },
  { files: ["src/inside.ts"], tests: ROOM_TESTS },
  { files: ["src/life.ts"], tests: ["life", "models"] },
  { files: ["src/ui/doorways.ts"], tests: ["doorways", "island", "touch"] },
  // The tests go into rooms by the list of buildings.
  { files: ["src/ui/islandMenu.ts"], tests: ROOM_TESTS },
  { files: ["src/ui/stats.ts"], tests: ["island", "models"] },
]
/** Files the browser tests never see. */
const UNSEEN = [
  /^tests\/unit\//,
  /^blender\//,
  /\.md$/,
  /^docs\//,
  /^\.gitignore$/,
  /^LICENSE$/,
  /^pyproject\.toml$/,
  /^scripts\/(python\.sh|phone\.ts|pack\.ts)$/,
]

/**
 * The source files a source file imports, by their paths from the top of the project. Only quoted paths that start
 * with `./` or `../` count, which is how the game writes them.
 */
export function importsOf(file: string, read: (file: string) => string | undefined): string[] {
  const source = read(file) ?? ""
  return [...source.matchAll(/(?:from|import)\s*\(?\s*"(\.{1,2}\/[^"]+)"/g)].map(([, path]) => {
    const resolved = posix.join(posix.dirname(file), path!)
    return /\.\w+$/.test(resolved) ? resolved : `${resolved}.ts`
  })
}

/** Every file reachable from `starts` by imports, except along the imports `skip` leaves out. */
function reachable(
  starts: string[],
  read: (file: string) => string | undefined,
  skip: (from: string, to: string) => boolean = () => false,
): Set<string> {
  const seen = new Set(starts)
  for (const file of seen) {
    for (const imported of importsOf(file, read)) if (!skip(file, imported)) seen.add(imported)
  }
  return seen
}

/**
 * The browser tests to run for a change to these files: undefined for all of them. `read` gives a source file's text,
 * or undefined if there is no such file.
 */
export function pickTests(changed: string[], read: (file: string) => string | undefined): string[] | undefined {
  const starts = new Set(PARTS.flatMap(({ files }) => files))
  // The page sets up each part, but past that, a part's file that shared code uses is shared.
  const shared = reachable([PAGE], read, (from, to) => from === PAGE && starts.has(to))
  const parts = PARTS.map(({ files, tests }) => ({ files: reachable(files, read), tests }))
  const tests = new Set<string>()
  for (const file of changed) {
    const spec = /^tests\/e2e\/(\w+)\.spec\.ts$/.exec(file)?.[1]
    if (spec) tests.add(spec)
    else if (UNSEEN.some((pattern) => pattern.test(file))) continue
    // Models are found by a pattern in render/files.ts, not imported, and a room's model only shows inside it.
    // The same goes for a room's decorations at Christmas.
    else if (/^src\/models\/(holiday\/)?rooms\//.test(file)) ROOM_TESTS.forEach((test) => tests.add(test))
    // Anything else that isn't the game's code: settings, the pages, the tests' helpers, other models, the styles.
    else if (!file.startsWith("src/") || !file.endsWith(".ts") || shared.has(file)) return undefined
    else {
      const owners = parts.filter((part) => part.files.has(file))
      if (owners.length === 0) return undefined // new or removed, so where it is used isn't known
      for (const { tests: its } of owners) its.forEach((test) => tests.add(test))
      tests.add(STARTS_UP)
    }
  }
  return [...tests].toSorted()
}

/** Reads the project's files from the disk, given the folder at its top. */
export function readProject(top: string): (file: string) => string | undefined {
  return (file) => {
    try {
      return readFileSync(join(top, file), "utf8")
    } catch {
      return undefined
    }
  }
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const tests = pickTests(process.argv.slice(2), readProject("."))
  console.log(tests === undefined ? "tests/e2e" : tests.map((test) => `tests/e2e/${test}.spec.ts`).join("\n"))
}

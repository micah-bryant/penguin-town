# Penguin Tycoon

A small browser game: build a snowy penguin island however you like.

**Play:** https://micah-bryant.github.io/penguin-tycoon/

There is no server. The island is kept in your browser, and you can download it as a file and upload it again.

## Development

Everything runs in a container, so Docker is the only requirement.

```bash
scripts/box.sh --net npm ci                        # install packages
scripts/box.sh --port 5173 npm run dev -- --host   # play at http://localhost:5173/penguin-tycoon/
scripts/box.sh scripts/check.sh                    # lint, format, types, unit tests, build, browser tests
scripts/box.sh npm run format                      # format the TypeScript
scripts/python.sh --fix                            # lint and format the Blender scripts
```

Add `?stats` to the address to see frame rate and draw calls.

| Folder                      | What is in it                                                         |
| --------------------------- | --------------------------------------------------------------------- |
| `src/sim/`                  | The rules: catalog, map, economy, saves. No drawing and no page code. |
| `src/render/`               | Everything drawn with Three.js.                                       |
| `src/ui/`                   | Panels and buttons, in plain DOM.                                     |
| `src/models/`               | The finished models, made by the scripts below.                       |
| `blender/`                  | Python scripts that build the models.                                 |
| `tests/unit/`, `tests/e2e/` | Tests of the rules, and tests in a real browser.                      |

`src/main.ts` connects the parts, `src/tools.ts` handles placing and selecting, and `src/autosave.ts` keeps the island in the browser.

### Adding or changing a building

1. Write `blender/models/<name>.py`. One unit is one tile, and the front faces -Y.
2. Build just that model with Blender 5.2, since rebuilding others changes their files without changing how they look:
   `blender --background --factory-startup --python-exit-code 1 --python blender/build_all.py -- <name>`
3. Add its entry to `src/sim/catalog.ts`. The unit tests check its size, position and triangle count.

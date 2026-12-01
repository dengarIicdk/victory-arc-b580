# Screenshots

Every frame here was sent by the player and measured with the same numbers, so they
can be compared rather than admired:

- **mean** — average brightness out of 255;
- **clip** — share of pixels blown out to white;
- **crush** — share of pixels with no detail left in the dark;
- **spread** — how much of the brightness range the frame actually uses.

## v2.1 — the build you download

| file | what it shows | measured |
|---|---|---|
| `01-lighting-high-contrast.png` | the game's High Contrast Shaders on: readable, and colourless | `mean 133.8 / clip 0.0% / spread 60.5`, colour at 4.5% of range |
| `02-lighting-setting-page.png` | that setting's page in the menu (16/17) | — |
| `03-tonemap-gain-070.png` | the same street with a brightness gain of 0.70, colour intact (measured on the source build; the gain switch arrives after v2.1) | `mean 131.6 / clip 0.0% / spread 61.0` |
| `04-tonemap-gain-055.png` | `gain 0.55`: darker, shadows sink to 21/255, glare ratio unchanged | `mean 108.2 / clip 0.0% / spread 44.3` |
| `05-vice-city-street.png` | Vice City strip, from the 77-minute session | `spread 34–59` |
| `06-vice-city-night.png` | night — the weakest end of this build | `crush 78.7%` |
| `07-vice-city-interior.png` | interior | `clip 0.0%` |

## The ray passes, switched on

`VICTORY_BVH_BUILDER=1` lets the game's own ray-hit shaders run instead of being
dropped. The picture becomes correct; the frame rate becomes 1.4 fps.

| file | measured |
|---|---|
| `08-ray-lit-house.png` | `mean 12.6 / clip 0.0% / crush 76.1%` — the first frame in this project with no blindness anywhere |
| `09-ray-lit-night.png` | `mean 43.4 / clip 0.0% / spread 43.0`, natural colour |

## Earlier sets, kept for comparison

| folder / file | what |
|---|---|
| `bad-1-washed-sky…`, `bad-2-flat…`, `bad-3-too-dark…` | the three shapes a wrong exposure takes: a washed sky (`mean 221 / spread 10`), a flat frame (`mean 114 / spread 5`), and one too dark (`mean 16 / crush 52%`) |
| `good-1-chapter1…`, `good-2-daylight…`, `good-3-dark-scene…` | the same build at settings that work (`spread 65 / 42 / 48`) |
| `prison-and-god-light/` | the first scenes where the layer's lighting stood up: a prison corridor at `mean 49`, staff corridor at `spread 74` |
| `vicetay-fast/` | the cooperating fork, `Vice-Tay`, for side-by-side |

The full local collection, sorted by subject (lighting, Vice City, XeSS, OptiScaler,
Vice-Tay, debug), stays outside this repository in the project's own `screens/`
folder — this one keeps the frames that answer a question.

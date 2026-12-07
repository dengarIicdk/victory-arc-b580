# Screenshots

Every frame here was sent by the player and measured with the same numbers, so they
can be compared rather than admired:

- **mean** — average brightness out of 255 (Rec.709 luma);
- **clip** — share of pixels blown out to white (luma 250 or more);
- **crush** — share of pixels with no detail left in the dark (luma 5 or less);
- **spread** — how much of the brightness range the frame actually uses (0.5th to 99.5th percentile).

## v2.4 — larp + OptiScaler + XeSS 2.0.2 + FSR frame generation 2x, 2026-12-07

One session, 3 min 23 s, closed by hand, no device removal. Arc B580, driver 32.0.101.9175,
Series S (1920x1080), upscaler 0.5 (960x544 inside), frame generation 2x. The proof that the upscale
is real is in OptiScaler's own log: **867** `XeSSFeatureDx12::EvaluateInternal Executing!!` lines at
`Input Resolution: 960x544`, XeSS `v2.0.2`, auto-exposure on.

| file | what it shows | mean | clip | crush | spread | fps on the HUD |
|---|---|---:|---:|---:|---:|---|
| `v24-01-shop-indoor.png` | indoors, the gun shop — **the frame with the remaining artifact** | 93.2 | 1.7% | 0.2% | 92.9 | 14 (28) |
| `v24-02-street-day.png` | day, street with palms and a billboard | 81.9 | 0.0% | 0.9% | 81.7 | 15 (29) |
| `v24-03-street-settings.png` | the same street with larp's F10 menu open (`Upscaler fsr / 0.5`, `Frame generation 2x`) | 81.1 | 0.0% | 1.0% | 80.8 | 14 (29) |
| `v24-04-title-settings.png` | the "Untested" page — the title's own renderer settings as it reads them | 81.7 | 0.0% | 1.0% | 81.2 | 15 (30) |
| `v24-05-parking-leonida.png` | parking lot, daylight — the cleanest frame of the set | 115.5 | 0.0% | 0.2% | 82.8 | 18 (36) |
| `v24-06-parking-van.png` | parking lot by the restaurant — clean, but the frame with `1% low 4 fps`, longest 1 442 ms | 110.6 | 0.0% | 0.9% | 86.5 | 13 (27) |

What the numbers say: **clip is 0.0% in every outdoor frame** and the range used is 81–87% of it, so
the black triangular shards and the blown-out sky of v2.3 are gone on this base. What they also say:
`v24-01` is the exception — `clip 1.7%` is the row of clipped fluorescent ceiling panels, and the
mosaic dithering on the carpet and the clothes is visible in the file itself. **Indoors is the open
symptom of v2.4, outdoors is not.** The fps column reads `rendered (presented)`: frame generation 2x
puts one generated frame between every two the title renders.

## v2.3 — the D3D12 on Vulkan, 2026-12-01

One session: 27 minutes, closed by hand, no crash. Arc B580, driver 32.0.101.9175, Series S
(1920x1080), vkd3d-proton 3.1 built from source with dxil-spirv `93ab44c5`, DXVK 3.2.

| file | what it shows | mean | clip | crush | spread | fps on the HUD |
|---|---|---:|---:|---:|---:|---|
| `v23-01.png` | night, the sound-detection pass — only outlines and light beams | 5.6 | 0.0% | 95.0% | 20.7 | 1.6 |
| `v23-02.png` | day, the beach shack — the frame with no glare at all | 89.1 | 0.0% | 7.1% | 80.1 | 7.5 |
| `v23-03.png` | day, character on the deck, boat behind | 67.9 | 0.0% | 19.3% | 74.0 | 5.8 |
| `v23-04.png` | world frame from the same session | 80.6 | 0.3% | 31.5% | 74.8 | — |
| `v23-05.png` | world frame from the same session | 81.5 | 0.3% | 37.8% | 84.7 | — |
| `v23-06.png` | world frame from the same session | 98.5 | 0.3% | 24.5% | 84.9 | — |
| `v23-07.png` | the F1 settings menu as it was measured | — | — | — | — | — |

What the numbers say, in one line: **clip stays at 0.0–0.3% and the day frames use 74–85% of the
brightness range**, which is what "the white glare is gone" looks like when measured. The v2.2 frames
of the same places clipped more and crushed more; the glare was the shoulder of the tonemap landing
twice.

What they also say, and it is not fixed: `v23-02.png` and `v23-03.png` carry **black triangular
shards on the character's clothes and cap**, and the shadows in `v23-03.png` are dithered into noise.
That is texture corruption on this path, not a brightness problem, and it is the open symptom of v2.3.

`v23-01.png` is dark on purpose — that pass renders outlines only. Its `crush 95.0%` is the scene, not
the exposure.

## v2.1 — the build before the Vulkan path

Frames from the 77-minute D3D12 session, with the same measurements, in
`01-lighting-high-contrast.png`, `02-lighting-setting-page.png`, `03-tonemap-gain-070.png` and the rest.
Kept for comparison: those are what the picture looked like while the glare was still there.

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

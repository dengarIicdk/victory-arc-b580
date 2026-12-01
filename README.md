# VIctory on Intel Arc — a configuration that holds

A ready-to-run build of [VIctory](https://github.com/trustno1-coder/VIctory-NVIDIA) for **Intel Arc**, from the
configuration that ran **67 minutes** without losing the device, reaching Vice City and saving. No compiling, no patching: download
`victory.exe` from the release, put it beside your own dump with `PLAY.bat`, start it.

## What it looks like

Measured on the frames themselves: `mean` is average brightness out of 255,
`clip` the share of blown-out pixels, `spread` how much detail survived.

**Lighting, the one thing still wrong.** The console got its sun occlusion from
ray queries; on Arc they fault, so a street that should be in evening shade is
lit like noon. The tonemap stops it from blowing out, but cannot add shading
that never happened.

| the setting that makes it readable | the same frame's exposure |
|---|---|
| ![high contrast shaders](screens/01-lighting-high-contrast.png) | ![gain 0.70](screens/03-tonemap-gain-070.png) |
| `mean 133.8 / clip 0.0% / spread 60.5` — the title's own *High Contrast Shaders* flatten the world to 4.5% colour, and that is the only way it stays watchable | `mean 131.6 / clip 0.0% / spread 61.0` — `VICTORY_TONEMAP_GAIN=0.70`, colour intact |
| ![the setting page](screens/02-lighting-setting-page.png) | ![gain 0.55](screens/04-tonemap-gain-055.png) |
| its page in the game's menu, 16/17 | `mean 108.2 / clip 0.0% / spread 44.3` — `gain 0.55`; shadows sink to 21/255, and the glare ratio is unchanged |

**Vice City, after 67 minutes in one session** (frames 1–7 of the same run that
never lost the device):

| | | |
|---|---|---|
| ![street](screens/05-vice-city-street.png) | ![night](screens/06-vice-city-night.png) | ![interior](screens/07-vice-city-interior.png) |
| the strip, `spread 34–59` | night, `crush 78.7%` — the dark end is where this build is weakest | interior, `clip 0.0%` |

## Three steps to run it

See **[INSTALL.md](INSTALL.md)** for the step-by-step version with the folder layout,
the SmartScreen note, the log path and the two in-game settings that matter.

**And what the ray passes do when they are allowed to run** (`VICTORY_BVH_BUILDER=1`,
same build, 1.4 fps — a look, not gameplay):

| | |
|---|---|
| ![ray lit house](screens/08-ray-lit-house.png) | ![ray lit night](screens/09-ray-lit-night.png) |
| `mean 12.6 / clip 0.0% / crush 76.1%` — the first frame in this project with no blindness anywhere in it | `mean 43.4 / clip 0.0% / spread 43.0`, natural colour |

## v2.1 — the session that finally outlived the wall

**[Download v2.1](https://github.com/dengarIicdk/victory-arc-b580/releases/tag/arc-b580-v2.1)**

| | v2 | **v2.1** |
|---|---|---|
| longest session | 24 minutes | **67 minutes** |
| ends in `0x887A0005` (device removed) | always | **did not** |
| frames presented | ~15 000 | **53 974** |
| XeSS upscales | — | **30 960**, all `code=0` |
| reached | prologue | **Vice City**, and it saved |

What did it: **upstream PR #546 by *gilmarcs***, merged 29 November — a mesh
pipeline left bound while other work is recorded hangs this driver, so a small
"rest" pipeline is bound in its place first. Our tree predated that merge; v2.1
carries it, plus a translator fix (an address built from two computed terms is
no longer refused: 1366 refusals → 0 over a 2680-program corpus), plus the
tonemap shoulder on by default (`clip 0.0%` in day, dusk and interior frames).

Two profiles, one binary: `PLAY-XESS.bat` (Intel XeSS + tonemap, 8.7 fps median
in the dense city, the 67-minute configuration) and `PLAY.bat` (the title's own
FSR at 960×540, 17.5 fps median outdoors). Three steps: put `victory.exe` and
the scripts beside your dump, unpack `xess-libs.zip` there for Sharp, start it.
Set the in-game brightness slider to minimum.

`arc-fixes-v2.1.patch` applies to upstream `64d4931` (33 files, 5213
insertions) and reproduces the binary's tree file for file.

## What it measured here

Arc B580 12 GB, driver **32.0.101.9175**, Windows 11 26200, Ryzen 7 5700X, 32 GB RAM, ReBAR on, `series-s`
(720p inside), cap 30, ray tracing off.

| | |
|---|---|
| longest session | **33 min 31 s** (2011 s) |
| session before that | **34 min 12 s** (2052 s) |
| `0x887A0004` / `0x8007000E` / device removals | **0** |
| fps | median 11.7, up to the 30 cap in light scenes; 8–15 in the world |
| story | prison prologue, store robbery, the chase, dialogue, boat scene (Chapter 1) |
| ended by | closing the window, not by a fault |

Two other B580 owners on the newer `VICTORY_MESH_REST=draw` path got 9 and 10 minutes to a fault; the release tag
`v2026.11.29.01` gives 622 pipeline refusals and 0.2 fps here. That is what this build is for.

## How to run

1. Download `victory.exe` from the release and put it **in your own dump's folder**, beside
   `game_scarlett_master.exe`.
2. Put `PLAY.bat` there too and double-click it.
3. If your dump is elsewhere, open `PLAY.bat` in Notepad and set `GAME=` to the full path — or just run it and it
   will ask for the path.
4. F1 in game is the settings menu, F3 the stats panel.

**No game files are included or linked here.** The build runs your own dump; nothing is downloaded.

## What is in the build

Base commit `64d4931b` of [trustno1-coder/VIctory-NVIDIA](https://github.com/trustno1-coder/VIctory-NVIDIA)
(27 Nov), compiled with the GNU toolchain (`1.98.1-x86_64-pc-windows-gnu`, `--features diagnostics`), plus the
patches in [`arc-fixes.patch`](arc-fixes.patch):

1. **Mesh unbind after the dispatch** — gilmarcs' level-1 workaround from
   [#227](https://github.com/trustno1-coder/VIctory-NVIDIA/issues/227): once a mesh dispatch has run, a trivial
   `vs_5_1` is bound in its place, so no mesh pipeline state is current when the next command list starts. This is
   the single change that turns "crashes in a minute" into "runs for half an hour" here.
2. **The pipeline library is never renamed over while mapped** — `host-pipelines.next` is written instead, and the
   next start promotes it. Renaming over a mapped file leaves a later run reading pages of zeros
   (`6 of the 7508 pages ... read as zeros`) and then `0x887A0004`.
3. **The library is serialised through an ordinary buffer** (`VICTORY_LIBRARY_MAP=0` behaviour), which is what
   later became a switch upstream.
4. **`--set` survives the warm-up restart** (`VICTORY_MENU_ARGS` used to drop it).
5. Left and right mouse buttons also press the triggers (aim and fire), since not everyone has a pad.

## Settings, and why

Everything is passed on the command line, because `play` deletes any `VICTORY_*` it was not told about and the F1
menu drops keys it does not manage:

| switch | why |
|---|---|
| `VICTORY_MENU_CONSOLE=series-s` | the only profile that reaches double-digit fps on a 12 GB Arc |
| `VICTORY_MENU_FPS=30` | steadier than uncapped |
| `VICTORY_AMBIENT=constant:0.3` | a flat stand-in light. The probe estimate (`0.5`, `0.8`) is not faster here and it **pulses** |
| `VICTORY_AMBIENT_AIR=0.8` | softens the blocky dithered shadow patches |
| `VICTORY_BVH_BUILDER=0` | the structure builder crashes the title on this card while loading |

## What is still wrong, honestly

Sunlit outdoor frames and the sky are blown out to white, and no setting in the layer moves it: changing the
stand-in light four times over shifts the measured frame brightness by 6 of 255. The title's own brightness slider
is the only lever that works — set it to its minimum and the picture becomes readable, at the cost of crushed
shadows. Ray-traced light is missing entirely, and with it the shadows that make the lighting look right;
`VICTORY_BVH_BUILDER=1` makes the title die while loading here.

If you have an Arc and this build crashes for you, please open an issue with your card, driver, Windows version
and the newest log from `%LOCALAPPDATA%\victory\logs` — every extra data point on this card helps.

## Licence

VIctory is GPL-3.0-or-later. This build is the same program compiled from the source above plus the patch in this
repository; the full source is public at the upstream link, so the corresponding source for this binary is that
source with `arc-fixes.patch` applied.

## What it looks like

Six frames, all from this build, measured over the scene area only (title bar and FPS strip cropped). "spread" is
the tonal spread: the higher it is, the more detail the frame actually carries.

| frame | mean | clipped (>=250) | spread | what it is |
|---|---|---|---|---|
| [good-1](screenshots/good-1-chapter1-mean75-spread65.png) | 75 | 0.0% | **65** | Chapter 1, the swamp at the house — washed sky, but trees, reeds and the character read clearly |
| [good-2](screenshots/good-2-daylight-mean166-spread42.png) | 166 | 0.0% | **42** | daylight scene, bright but with real structure |
| [good-3](screenshots/good-3-dark-scene-mean52-spread48.png) | 52 | 0.1% | **48** | a darker moment, no clipping and no crushed black |
| [bad-1](screenshots/bad-1-washed-sky-mean221-spread10.png) | 221 | 0.0% | **10** | the same thing that hits everyone: a sky that fills the frame, flat and detail-free |
| [bad-2](screenshots/bad-2-flat-mean114-spread5.png) | 114 | 0.0% | **5** | the worst case, no tonal range at all |
| [bad-3](screenshots/bad-3-too-dark-mean16-crush52.png) | 16 | 0.0% | 18 | too dark instead: 52% of pixels at or below 12 |

The point of showing both ends: the layer can draw this correctly — the first three frames are a normal game picture
with readable geometry, textures and HUD. What it cannot do is light a scene the sun fills, because the ray-traced
shadows that would cut that light are missing (`VICTORY_BVH_BUILDER=1` kills the title on this card while loading).

The HUD stays sharp in every frame; the title's own brightness slider is the only lever that moves the blown-out
cases, at the cost of crushing shadows.

### Interiors and light shafts

These five show what the layer does when a scene is *not* filled with direct sun: textured walls, readable
geometry, and in three of them the prison's volumetric light shafts. All five are VIctory-NVIDIA on the same card,
from runs earlier the same day — they are here as the reference for what the renderer can already do, and as the
target the ray-traced stages have to keep.

| frame | mean | spread | what it shows |
|---|---|---|---|
| [staff corridor](screenshots/prison-and-god-light/staff-corridor-textures-mean147-spread74.png) | 147 | **74** | the store interior: stucco walls, a cardboard box, a dithered cast shadow, the "Staff Only" sign — textures and geometry all present |
| [god light, gate](screenshots/prison-and-god-light/god-light-gate-mean105-spread68.png) | 105 | **68** | the prison gate with shafts of light through the bars and two silhouettes |
| [god light, gold](screenshots/prison-and-god-light/god-light-gold-mean117-spread65.png) | 117 | **65** | the same block from another angle, warm light across the room |
| [god light, common room](screenshots/prison-and-god-light/god-light-common-room-mean122-spread62.png) | 122 | **62** | the common room, light falling through the windows |
| [prison corridor](screenshots/prison-and-god-light/prison-corridor-mean49-spread33.png) | 49 | 33 | a dim corridor, no clipping and no crushed black |

Spread 62-74 is a normal picture by the measure used everywhere in these reports (the blown-out sky cases sit at
5-10). Note that the shafts themselves are the title's bloom, not ray-traced light: what is missing is the shadow
that should cut them, which is why the same light climbs to 221 mean and spread 10 when nothing dilutes it.

## If it crashes, read this first

Twenty people set this up in the first evening and one wrote in with a log, so this section exists to save the next one the
trip. In order of how often each is the answer.

### 1. Crashes within seconds, or dies right after the intro

Look in your log for a failed read of the title's own data:

```
WARN victory_hle::modules::dstorage: dstorage: request failed: zlib options=0x1
     offset=... source_size=... destination_size=...
```

If that line is there, **the problem is your copy of the game, not the layer.** A truncated or zero-filled archive keeps the
right file size and still fails like this. Check your files against a manifest for the release you own, and re-copy whichever
file does not match. This is the single most common cause of an instant crash.

### Windows 10: "this PC's Direct3D 12 runs shader model 6.5, and the game needs 6.6"

That message is not about your graphics driver, and no driver update will clear it. The layer needs **Agility SDK 1.606 or
later** to get shader model 6.6 (and 1.616+ for 6.8), and Windows 10 does not ship one.

You can confirm which runtime the layer actually picked, in the first lines of the log:

```
host shader model model=6.8 runtime=Some("...\D3D12Core.dll")
```

If that line says 6.5, the copy it found is too old. Fix, in this order:

1. Get the latest **DirectX 12 Agility SDK** from Microsoft (the standalone SDK release, not the whole Windows SDK).
2. Take `D3D12Core.dll` out of its `x64` folder.
3. Put it in a `D3D12\` folder **beside `victory.exe`**, or anywhere up to three folders above it, or point
   `VICTORY_D3D12_SDK_PATH` at it. The order the layer searches is: `VICTORY_D3D12_SDK_PATH`, `<exe>\D3D12\`, `<exe>\`,
   three parents, `<current folder>\D3D12\`.

Use **`Microsoft.Direct3D.D3D12` 1.614.1** from NuGet (unpack the `.nupkg`, it is a zip, and take
`build
ativeind\D3D12Core.dll`). That is the version this release was built against.

**The file has to be the real runtime, not a proxy.** `victory.exe` reads the version out of whatever sits in
`D3D12\D3D12Core.dll` and then asks Windows for exactly that version, so a file whose version Windows cannot serve fails
quietly, and one that is newer than the loader accepts fails loudly with `0x887E0003` ("the D3D12 SDK version configuration
of the host exe is invalid"). Copying `D3D12Core.dll` from OptiScaler's `D3D12_OptiScaler` folder into `D3D12\` is therefore
a coin toss: it worked once, from its own folder, and did nothing for two other users from ours.

One Windows 10 user reached shader model 6.8 by leaving OptiScaler's folder where it was and letting the layer find its
`D3D12Core.dll` in place (`runtime=...OptiScaler\D3D12_OptiScaler\D3D12Core.dll` in his log). If you want that without the
upscaler hooking anything, rename `OptiScaler.dll`, `nvngx.dll` and `OptiScaler.ini` in the game folder to `*.off`: the
runtime stays, the hooking stops.

### 2. You have 16 GB of RAM (or less)

This build wants roughly **24 GB private** by the time it reaches the world. On 16 GB, Windows starts trimming during the
intro and the layer's reads fail in odd places, including the one above.

- keep the page file **system-managed** (do not fix it at a small size);
- close everything that is not the game, the browser included;
- do not expect the 33-minute sessions in the release notes on 16 GB. Another B580 owner with 16 GB measures 9-10 minutes
  before memory pressure ends it, which is a different fault, not a worse one.

### 3. Warnings that are not your problem

These appear in every working session on an Arc and mean nothing:

```
host view heap capped at 1000000; views past it read a null slot count=1245184
Streamline: DLSS Super Resolution is not supported here: no supported adapter found
FFX FSR4 ACO: DeserializeComputePipelineStateX FAILED hr=0x80004001 ... falling back to NewBE
a pipeline creation method that is not implemented
```

The card has no DLSS, and the title's FSR4 path is not available on Battlemage. The layer says so out loud and continues.

### 4. Where the log is, and what to send

`%LOCALAPPDATA%ictory\logs\` — the newest `victory-nvidia-play-*.log`. Attach it to an issue, and say:

- your card, driver version, Windows build and RAM;
- whether it dies at the same moment every time or wanders;
- if the title wrote a `crashcontext.log` next to its dump, include it: it names the faulting module and address, which the
  layer's log cannot.

Three useful sentences beat a paragraph of description: what you did, what you saw, what the log's last ten lines say.

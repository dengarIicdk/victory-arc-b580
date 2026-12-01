# VIctory on Intel Arc — a build that holds

A ready-to-run build of [VIctory](https://github.com/trustno1-coder/VIctory-NVIDIA)
for **Intel Arc** graphics cards. No compiling, no patching: download one file, put
it beside your own game, double-click a `.bat`.

You need your own copy of the game. Nothing here contains or downloads it.

**What v2.1 fixed:** the wall at 20–24 minutes, where every session used to end in
`DXGI_ERROR_DEVICE_HUNG`. The longest run on a B580 here is **77 minutes, 63 149
frames, zero device removals**, ended by the player closing the window. That fix is
upstream PR #546, ported.

**What it did not fix:** the device can still go away on this card, and the crash does
not correlate with anything we can predict yet — one session held an hour, another
died after 7 minutes on the same binary. If that happens to you, read
[If the device goes away](#if-the-device-goes-away) below.

## Download

From the [v2.1 release](https://github.com/dengarIicdk/victory-arc-b580/releases/tag/arc-b580-v2.1):

| file | size | needed |
|---|---|---|
| `victory.exe` | 77 MB | always |
| `PLAY-FAST.bat` | 1 KB | always — pick one of the two |
| `PLAY-SHARP.bat` | 1 KB | always — pick one of the two |
| `xess-libs.zip` | 70 MB | only for SHARP |
| `START-HERE.txt` | 2 KB | the same three steps, in a file |

Nothing else in the release is required; the patch and the screenshots are for
people who want to check the work.

## Which file to start

Two profiles, one `victory.exe`. Start with **Fast**; switch to **Sharp** if you
would rather have a sharper picture than a smoother one.

| | **Fast** — `PLAY-FAST.bat` | **Sharp** — `PLAY-SHARP.bat` |
|---|---|---|
| render size | 960×540, scaled by the game's own FSR | 1280×720, scaled by **Intel XeSS** |
| sharpness | softer, more stair-steps | clearly sharper, more fine detail |
| speed measured here | **17.5 fps** median outdoors, best frame 24 | **8.7 fps** median in the dense city, 15.7–18.5 by scene outdoors |
| needs `xess-libs.zip` | no | **yes** — unpack it into `xess\` |
| extra effects | — | a tonemap shoulder that removes blown-out highlights |
| choose it when | you want the game to feel smoother | you want it to look closer to the real thing |

Both use the same binary, so you can try one, close it, and run the other. They
share the shader cache, so the second one starts faster.

If your card is not an Arc, this build still works, but the numbers above are from a
**B580 / 12 GB / driver 32.0.101.9175**.

## Three steps

1. Put `victory.exe` and the `.bat` files **in the folder that holds your
   `game_scarlett_master.exe`** — not a subfolder.
2. For Sharp, unpack `xess-libs.zip` there too, so you have
   `xess\libxess.dll`, `xess\libxell.dll`, `xess\libxess_fg.dll`.
3. Double-click `PLAY-FAST.bat` or `PLAY-SHARP.bat`.

Windows will warn about `victory.exe` (SmartScreen — the file is new and unsigned):
**More info → Run anyway**. Some antivirus tools quarantine it; that is why the file
may vanish after unpacking.

The full step-by-step, with the folder layout and the log path, is in
**[INSTALL.md](INSTALL.md)**.

### Before the first launch: preload

The layer has to compile about 1 500 pipelines before the game runs smoothly, and it
does that **inside the game** if you let it: that is the "minutes of black window, then
1.5 fps" everyone sees. It can be done beforehand instead:

```
PRELOAD.bat          (in the release, beside victory.exe)
```

Long — tens of minutes — and **safe to stop**: run it again and it continues where it
stopped. When it prints `Done`, start the game. Expect the first minutes in-game to be
slow anyway; the frame rate settles after the pipeline queue empties.

If you skip this, the game still works, but the first few minutes of **every** launch
are spent compiling, and a launch that compiles a lot is also the one most likely to
end in a device removal.

### If the device goes away

`0x887A0005` / `0x887A0006` in the log means Windows took the card away, not that the
game crashed. The default watchdog waits 2 seconds for a frame and then removes the
device; with frames near a second plus a compile burst, that is reachable. To raise it
(administrator, then reboot):

```
reg add "HKLM\SYSTEM\CurrentControlSet\Control\GraphicsDrivers" /v TdrDelay /t REG_DWORD /d 60 /f
reg add "HKLM\SYSTEM\CurrentControlSet\Control\GraphicsDrivers" /v TdrDdiDelay /t REG_DWORD /d 60 /f
```

Delete both values to go back to the default. This does not make the game faster; it
only stops Windows from removing a card that is merely slow.

## Two settings worth changing in the game

- **Brightness slider → minimum.** The game clips its own highlights before the
  layer ever sees the frame, so this is the only control that acts early enough.
- The game's **High Contrast Shaders** (menu page 16/17) flatten the world to grey
  with outlines. It hides the blown-out look but removes the colour — use it if the
  brightness is unbearable, leave it off if it is not.

## What it looks like

Full set in **[screenshots/ ](https://github.com/dengarIicdk/victory-arc-b580/tree/main/screens)** — each frame with its measured numbers.

| | | |
|---|---|---|
| ![street ](https://raw.githubusercontent.com/dengarIicdk/victory-arc-b580/main/screenshots/05-vice-city-street.png) | ![night ](https://raw.githubusercontent.com/dengarIicdk/victory-arc-b580/main/screenshots/06-vice-city-night.png) | ![interior ](https://raw.githubusercontent.com/dengarIicdk/victory-arc-b580/main/screenshots/07-vice-city-interior.png) |
| Vice City, from the 77-minute session | night — the darkest end is the weak spot | interior, `clip 0.0%` |

## If it crashes

The log is the only thing that answers questions. It is here:

```
%LOCALAPPDATA%\victory\logs\victory-nvidia-play-<date>-<pid>.log
```

Attach it with one sentence about what you were doing. Two lines are worth quoting
yourself: the `host GPU device removed` / `0x887A…` line, and the `# console=` line
at the top, which lists every switch that run used.

**16 GB of RAM?** Set the pagefile to a fixed 16 GB first (System → Advanced →
Performance → Advanced → Virtual memory). A run that runs out of *commit* dies with
a title crash that looks like a graphics fault and is not.

## What is still wrong, plainly

- **An evening street is lit like noon.** The console got its sun occlusion from ray
  queries; this build has none, so surfaces that should be in shade are lit. A
  tonemap can stop the clipping, but it cannot add shading that never happened.
  There is an experimental switch (`VICTORY_BVH_BUILDER=1`) that lets the game's own
  ray passes run: the picture becomes correct — natural colour, `clip 0.0%`, no
  blindness — at **1.4 fps**, which is a look, not gameplay. See
  the project notes (`rt-plan.md`) for what a playable version
  would take.
- **The dense city is slow.** 8.7 fps on Sharp, 17.5 on Fast, both measured outdoors.
- **No hardware ray tracing.** The layer builds no acceleration structures, and the
  shaders carry no `RayQuery` or `TraceRay` instruction (checked across 2 680 dumped
  console programs), so the ray work above runs as ordinary compute, without the
  card's ray-tracing units. That is exactly why it costs what it costs.
- Cached console pipelines (an experimental path) load and then get their dispatches
  dropped — see the upstream issue for the translator work that stands in the way.

## Checksums

`SHA256SUMS.txt` in the release. Verified after publishing.

## For developers

Source patch, base commit, build command, every environment switch and the measured
results are in **[DEVELOPERS.md](DEVELOPERS.md)**.

## Licence

Same as upstream VIctory. The build contains no game data.

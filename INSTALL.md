# Install v2.4

You need your own copy of the game. Nothing here contains or downloads it.

## Read this before you start

**v2.4 does not ship `victory.exe`.** It runs the **Intel Arc port of `larp`**
(`cnf-larp-arc-b580`, build `v2026.12.07-b580`: larp `amd-test` @ `470523c` plus the `C1`–`C7`
commits) and puts **OptiScaler v10.0.0-dev** in front of it, so **Intel XeSS 2.0.2** answers the
title's upscaler and **FSR frame generation 2x** runs on top. On an Arc B580, in one session:

```
3 min 23 s, closed by hand    no device removal
13.1-18.0 fps rendered        27-36 fps presented (FG 2x)   7 000-11 236 draws/frame
867 XeSS upscales at 960x544 -> 1920x1080 in OptiScaler's own log
```

The base changed for two reasons. That port already carries the translator fixes we were writing
ourselves (`RayQuery::Committed*` branch guard, typed table atomics, empty-TLAS UAV barrier,
`mesh_rest`, `LIST_CUT`/`ALLOCATOR_PER_LIST`/`COMMAND_MEMORY`, the 120-frame PSO wait window), and
it has a **mod loader**: `larp.exe` implements DXGI itself, so a `dxgi.dll` proxy beside the game is
never loaded — a DLL in `bin\mods\` is, and it is loaded before the D3D12 device exists.

**What is still wrong, so nobody wastes an evening:** indoors the picture still dithers (carpet,
clothes) and emissive ceiling panels clip to flat white; outdoors the frames are clean. One streaming
hitch can reach 1.4 s and frame generation makes it twice as long on screen. Ray tracing is available
in this base and is **not** turned on here — RT plus this frame rate is not playable on 12 GB.

If you would rather stay on the v2.3 Vulkan path (`victory.exe` + `d3d12.dll`/`d3d12core.dll`/
`dxgi.dll`), install [v2.3](https://github.com/dengarIicdk/victory-arc-b580/releases/tag/arc-b580-v2.3)
instead; that path is a different program and none of the files here are used by it.

## 1. Get the three pieces

| what | where | what it gives you |
|---|---|---|
| **the base** | `cnf-larp-arc-b580-v20261207-win64-FULL.zip` from [the port's release](https://git.gtahub.st/maximaster3557/cnf-larp-arc-b580/releases) | `bin\larp.exe`, `bin\D3D12\`, `bin\fsr\`, `bin\shader-replace\`, `launch\` |
| **the upscaler proxy** | OptiScaler `v10.0.0-pre1` nightly **20261207** (or 20261129) from [OptiScaler-nightly](https://github.com/optiscaler/OptiScaler-nightly/releases) | `OptiScaler.dll`, its `OptiScaler\` folder with `libxess.dll` 2.0.2, `libxess_dx11.dll`, `libxess_fg.dll`, `libxell.dll` |
| **the config pack** | `arc-b580-v2.4-config.zip` from [this release](https://github.com/dengarIicdk/victory-arc-b580/releases/tag/arc-b580-v2.4) | the launcher, `OptiScaler.ini` with the switches this build was measured with, `START-HERE.txt`, `SHA256SUMS.txt` |

Binaries are deliberately not hosted here: `larp.exe` is GPL-3.0-or-later with its source in the
port's repository, OptiScaler under its own licence, the XeSS libraries under Intel's.

## 2. Put it together

Extract the port's package anywhere, then:

```
<larp>\
    bin\
        larp.exe
        D3D12\  fsr\  shader-replace\
        mods\
            OptiScaler.dll                  <- from the OptiScaler nightly
            OptiScaler.ini                  <- FROM THE CONFIG PACK, replaces OptiScaler's own
            OptiScaler\                     <- from the OptiScaler nightly (libxess.dll etc.)
    launch\
        run-b580-opti-xess-1080p.bat        <- from the config pack
    cache\  data\  logs\
```

`bin\mods\` may not exist yet — create it. The `OptiScaler.ini` from the pack is what makes this a
v2.4 run; the stock one leaves `Dx12Upscaler=auto`:

```
Dx12Upscaler=xess
Dxgi=false
StreamlineSpoofing=auto
LogToFile=true
```

## 3. Point the launcher at your game

Open `launch\run-b580-opti-xess-1080p.bat` in a text editor and change one line, keeping the quotes:

```
set "GAME_EXE=<your game folder>\game_scarlett_master.exe"
```

The launcher sets what the measured run used, and three of them matter:

- `LARP_NO_MODS=0` — **the stock launcher sets 1 and that alone stops OptiScaler from loading**;
- `LARP_UPSCALER=fsr`, `LARP_UPSCALER_SCALE=0.5` — the layer answers the title's upscaler with FSR at
  half the linear size (960×544), and OptiScaler is the provider behind it;
- `LARP_RESOLUTION=1080p`, `LARP_PIPELINE_WAIT_MS=8`, `LARP_D3D12_DRED=1`, `LARP_PERF_OVERLAY=1`.

## 4. Check the two logs before you play long

The layer's log (`logs\play-opti-latest.log`) must say, near the top:

```
Mod OptiScaler loaded (…\bin\mods\OptiScaler.dll).
```

and OptiScaler's own log (`bin\mods\OptiScaler.log`) must say:

```
OptiScaler v10.0.0-dev (…) loaded
Upscalers.Dx12Upscaler: xess
XeSSProxy::InitXeSS LoadResult: true
XeSS Version: v2.0.2
```

The line that proves the upscale is real only appears **in the world, never in a menu**:

```
XeSSFeatureDx12::EvaluateInternal Executing!!     Input Resolution: 960x544
```

In our run that count was **867**. If the panel in game says XeSS but this line never appears, XeSS is
not in the path — that is exactly the trap described in
[issue #2](https://github.com/dengarIicdk/victory-arc-b580/issues/2).

## 5. In game

- **INSERT** — OptiScaler's menu: upscaler, frame generation, spoofing.
- **F10** — larp's own menu (upscaler, frame generation 2x, sharpening, exposure).
- Frame generation is **2x and nothing more** on this card: XeSS-FG and FSR 3.1 FG are both 2x, and
  the 3x–6x path is DLSS-G, which is NVIDIA-only.

## 6. Switching the upscaler without reinstalling

`switch-opti.bat` at the package root copies one of `bin\mods\opti-presets\xess.ini` /
`fsr.ini` over `OptiScaler.ini`:

```
switch-opti.bat xess     OptiScaler provides XeSS 2.0.2
switch-opti.bat fsr      OptiScaler passes through to FSR (ffx), i.e. the layer's own path
```

The launcher is the same for both. This is how the indoor dithering is being bisected: same save, same
spot, one switch, and the `EvaluateInternal` lines are either there or not.

## 7. If something goes wrong

| symptom | cause and fix |
|---|---|
| `Mod OptiScaler loaded` is missing from the layer's log | `LARP_NO_MODS=1` is in your command line, or `bin\mods\OptiScaler.dll` is not where you think it is |
| OptiScaler loads, but no `XeSSFeatureDx12` lines ever appear | you never left the menus, or `Dx12Upscaler` is still `auto`/`ffx`; check `OptiScaler.ini` and use `switch-opti.bat xess` |
| `host view heap: title slots past 606782 read a null slot` | VRAM pressure at 9.9–10.2 GB of 12: lower `LARP_TEXTURE_MAX_DIM` (1024 → 768/512) or the stream budget |
| `the title found no audio output it could use` | seen once in our run; check the Windows playback device before blaming the port |
| one 1–1.4 s hitch while driving | streaming: `LARP_PIPELINE_WAIT_MS=8` keeps the frame non-blocking, frame generation doubles the hitch on screen; cap at 30 in the meantime |
| `0x887A0006` / device removal | none in the measured v2.4 run; capture `logs\play-opti-latest.log` and open an issue with it, DRED data is already on |

Logs worth attaching: `logs\play-opti-latest.log`, `bin\mods\OptiScaler.log`, and one screenshot of the
place that looks wrong.

## 8. Going back

- To the v2.3 Vulkan path: run that release instead; nothing in this folder is used by it.
- To the plain B580 port without the upscaler proxy: rename `bin\mods` to `bin\mods.off` (or launch with
  the port's own `launch\run-b580-1080p.bat`, which sets `LARP_NO_MODS=1`).
- To FSR instead of XeSS, with everything else unchanged: `switch-opti.bat fsr`.

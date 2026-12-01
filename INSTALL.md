# Install v2.1

You need your own copy of the game. Nothing here contains or downloads it.

## 1. Get the files

Download from [the v2.1 release](https://github.com/dengarIicdk/victory-arc-b580/releases/tag/arc-b580-v2.1):

| file | size | what for |
|---|---|---|
| `victory.exe` | 76 MB | the layer itself; both profiles use it |
| `xess-libs.zip` | 69 MB | Intel XeSS, only for the Sharp profile |
| `PLAY-SHARP.bat` | — | profile A: XeSS + tonemap (the configuration that ran 77 minutes) |
| `PLAY-FAST.bat` | — | profile B: the title's own FSR at 960×540, no XeSS |
| `SHA256SUMS.txt` | — | to check the download |

## 2. Put them beside the game

Put `victory.exe` and the `.bat` you want **in the folder that holds your
`game_scarlett_master.exe`**. Not a subfolder, not the drive root.

For the Sharp profile, unpack `xess-libs.zip` there as well, so you end up with:

```
<your game folder>\
    game_scarlett_master.exe      (yours)
    victory.exe
    PLAY-SHARP.bat
    xess\libxess.dll
    xess\libxell.dll
    xess\libxess_fg.dll
```

Windows will warn about `victory.exe` (SmartScreen) because the file is new and
unsigned — "More info" → "Run anyway". Some antivirus products quarantine it; if
the file disappears after you unpack it, that is why.

## 3. Start it

Double-click `PLAY-SHARP.bat`. A console window opens and stays open; that is the
layer talking. If the dump is somewhere else, the script asks for the path to
`game_scarlett_master.exe` — paste it **without quotes**.

First launch takes minutes of a black window and low fps: pipelines are being
built and cached. Later launches reuse them and start much faster.

## 3a. Optional but recommended: preload once

Run `PRELOAD.bat` from the release before the first game launch. It translates the
shaders and makes the pipelines **before** the game needs them — tens of minutes, safe
to stop and resume. Without it, the first minutes of every launch are spent compiling
inside the game, at about 1.5 fps, and those launches are the ones most likely to end
in a device removal.

## 4. Set two things in the game

- **Brightness slider → minimum.** The title clips its own highlights before the
  layer sees them, so this is the only control that acts early enough.
- The title's **High Contrast Shaders** (menu page 16/17) make the picture
  readable but flat and colourless. Turn it off if you can stand the brightness;
  turn it on if you cannot.

## If something goes wrong

The log is the only thing that answers questions. It is here:

```
%LOCALAPPDATA%\victory\logs\victory-nvidia-play-<date>-<pid>.log
```

Paste it (or a link to it) with a sentence about what happened. Two lines in it
are worth quoting yourself:

- the `host GPU device removed` / `0x887A…` line, if the card went away;
- the `# console=` line at the very top, which lists every switch the run used.

**16 GB of RAM?** Set the pagefile to a fixed 16 GB before a long session:
System → Advanced → Performance → Advanced → Virtual memory → Change. A run that
reaches `available_commit_mib` near zero dies with a title crash that looks like a
graphics fault and is not.

## What is different in v2.1

- Sessions no longer die at 20–24 minutes. Longest recorded here: **77 minutes,
  63 149 frames, zero device removals** (upstream PR #546, ported).
- A shader address built from two computed terms is no longer refused: that
  refusal went 1 366 → 0 over a 2 680-program corpus, so more of the title's
  shaders translate instead of being dropped.
- A tonemap shoulder is on by default: `clip 0.0%` in day, dusk and interior
  frames. The shoulder is on by default in SHARP; a separate brightness gain
  arrives in the next build, and the setting that acts today is the game's own
  brightness slider.
- The lighting itself is still wrong in one specific way: the console got sun
  occlusion from ray queries and Arc has none, so an evening street is lit like
  noon. See `rt-plan.md` upstream in this repository for what that would take.

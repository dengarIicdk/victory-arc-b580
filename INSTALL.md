# Install v2.3

You need your own copy of the game. Nothing here contains or downloads it.

## Read this before you start

This release runs the layer's D3D12 on **Vulkan** through **vkd3d-proton 3.1** (built from source for this
release), with **DXVK 3.2** providing the swap chain. On an Arc B580, in one session:

```
27 minutes, closed by hand   277 frames of the world   median 6.7 fps   no crash, no device removal
```

and the white glare that v2.2 had is gone (`clip` 0.0–0.3% in the measured day frames).

**What is still wrong, so nobody wastes an evening:** black triangular shards on characters and dithered
noise in shadows — texture corruption on this path, not a brightness problem, not fixed. And the first
launch spends a long time compiling pipelines to SPIR-V before the world appears.

If you would rather stay on the machine's own D3D12 driver, install
[v2.2](https://github.com/dengarIicdk/victory-arc-b580/releases/tag/arc-b580-v2.2) instead: that release
does not carry these three DLLs, and its launchers are built for that path.

## 1. Get the files and check them

From [the v2.3 release](https://github.com/dengarIicdk/victory-arc-b580/releases/tag/arc-b580-v2.3):

| file | size | what for |
|---|---|---|
| `victory.exe` | 78 MB | the layer itself |
| `d3d12.dll` | 0.4 MB | vkd3d-proton's loader — without it nothing changes |
| `d3d12core.dll` | 9.1 MB | vkd3d-proton's translation |
| `dxgi.dll` | 5.4 MB | DXVK, the swap chain |
| `PLAY-VK23.bat` | — | one-click start |
| `SHA256SUMS.txt` | — | the checksums |

Check the download **before** running anything, because a truncated `d3d12core.dll` gives a device that is
created and then does nothing — which looks like a bug in the game:

```
certutil -hashfile d3d12core.dll SHA256
certutil -hashfile victory.exe SHA256
```

Compare each with the line for the same file in `SHA256SUMS.txt`.

## 2. Put them beside the game

All of them go in the folder that holds your `game_scarlett_master.exe` — that is what makes the three DLLs
be found:

```
<your game folder>\
    Game\
        game_scarlett_master.exe      (yours, wherever it actually is)
    victory.exe
    d3d12.dll
    d3d12core.dll
    dxgi.dll
    PLAY-VK23.bat
```

Windows will warn about `victory.exe` (SmartScreen) because the file is new and unsigned: "More info" →
"Run anyway". Antivirus products sometimes quarantine the DLLs, so after unpacking, check that all three
are there.

## 3. Point the launcher at your game

Open `PLAY-VK23.bat` in a text editor and change one line, keeping the quotes:

```
set "GAME=<your game folder>\Game\game_scarlett_master.exe"
```

## 4. Start it

Double-click `PLAY-VK23.bat`. A console window opens and stays open; that is the layer talking.

The window comes up in a couple of seconds — our own logs have the swap chain up 3.4 seconds after start, and
a reporter measured his first frame at 2.0. What takes longer is the **world**: a pipeline that is asked for
the first time is compiled to SPIR-V before it can be used, and while that happens the picture can stay black
or empty. Things that move during that time: `vkd3d-proton.cache` beside `victory.exe` gets bigger, and the
console prints shader and pipeline lines. If both stop for a long while, nothing is lost by closing it — the
cache keeps what was already done.

The open issues in this repository are about the D3D12 path; this release does not use it.

## 5. In game

- **F1** opens the layer's settings menu. The launcher already sets the switches this release was measured
  with, so nothing there needs changing.
- If the picture is too bright for you, the title's own **brightness slider** is the control that acts
  earliest — it clips the highlights before the layer sees them.

## 6. Going back to the D3D12 path

Delete `d3d12.dll`, `d3d12core.dll` and `dxgi.dll` from the game folder. `victory.exe` then creates its
device on whatever D3D12 the machine has, which is the path v2.2 ships. For v2.2's launchers and settings,
use [the v2.2 release](https://github.com/dengarIicdk/victory-arc-b580/releases/tag/arc-b580-v2.2).

## If it crashes about half a minute after you close the game

This is reported by players and it is not a crash during play: the picture is gone, the session is over, and
the error arrives roughly thirty seconds later.

What we can say honestly: the launcher **can** restart itself through `powershell.exe` with switches taken
from its own saved settings, so a restart is one possible source of an error that arrives after the game has
closed. We cannot confirm that it is the source: the delay in the code is three seconds, not thirty. Treat
this as a workaround, not as a diagnosis.

**What to do:** if the game lets you save first, save. Then close it with **Alt+F4**, wait until nothing of it
is left running, and start `PLAY-VK23.bat` by hand rather than letting anything restart it. That is how the
author runs this release.

**No fix is planned for this.** It costs a restart, not a session, and there are real defects ahead of it in
the queue.

## If something goes wrong

The log is the only thing that answers questions:

```
%LOCALAPPDATA%\victory\logs\
```

The newest `victory-nvidia-play-*.log` is the run. Three lines in it are worth quoting yourself:

- the `host GPU device removed` / `0x887A…` line, if the card went away;
- the `# console=` line at the top, which lists every switch the run used;
- the frame-rate line, which splits the frame:
  `copies … ms / … MB, textures …, … on the GPU, … copying back`.

Our own crash reports, with stacks, are appended here:

```
%LOCALAPPDATA%\victory\data\7952987A\crashes.log
```

**16 GB of RAM?** A long session can reach the commit limit and die with a title crash that looks like a
graphics fault. A fixed pagefile (System → Advanced → Performance → Advanced → Virtual memory) is the
usual remedy.

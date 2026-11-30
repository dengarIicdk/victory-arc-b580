# VIctory on Intel Arc — a configuration that holds

A ready-to-run build of [VIctory](https://github.com/trustno1-coder/VIctory-NVIDIA) for **Intel Arc**, from the
one configuration we got to run for half an hour without losing the device. No compiling, no patching: download
`victory.exe` from the release, put it beside your own dump with `PLAY.bat`, start it.

## Two profiles in v2

**[Download v2](https://github.com/dengarIicdk/victory-arc-b580/releases/tag/arc-b580-v2)**

| profile | file | what it gives | measured on a B580 |
|---|---|---|---|
| **Fast** | `victory.exe` | the title's own FSR at 960x540 with dropped mips | **24 fps**, 21-minute sessions |
| **Sharp** | `victory-xess.exe` + `xess-libs.zip` | Intel **XeSS** answers the title's upscale calls inside the layer | 16-18.5 fps, sharpest picture measured (luma `spread 72.4`) |

`spread` is the standard deviation of luma in a frame; higher is more detail.

Fast is three steps: `victory.exe` and `PLAY.bat` beside your dump, double-click,
wait out the shader warm-up. Sharp needs `xess-libs.zip` unpacked beside it and
`PLAY-XESS.bat`; in game the upscale only fires in the world, never in menus. The
log line that proves XeSS is really working:

```
xess-sr: dispatch call=0 code=0 packed=false writable=true render=[1280, 720] upscale=[1920, 1080]
```

## What is still broken

- **Sunlit scenes and sky blow out to white.** It is inside the title: the layer's
  whole lighting term moved an outdoor frame by 6/255 when changed by 4x. The
  in-game brightness slider is the only thing that helps.
- Long sessions end in `0x887A0005` / `0x887A0006`; 21 and 24 minutes are our best.
- No hardware ray tracing on this card.
- `VICTORY_XESS_FG=1` (frame generation) is in the binary but untested here.

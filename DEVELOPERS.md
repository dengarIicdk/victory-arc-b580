# For developers

Everything here was measured on **Ryzen 7 5700X / Intel Arc B580 12 GB / 32 GB /
Windows 11 26200 / driver 32.0.101.9175**. Numbers without a machine behind them
are marked as such.

## Where this build comes from

- Upstream: [`trustno1-coder/VIctory-NVIDIA`](https://github.com/trustno1-coder/VIctory-NVIDIA).
- Base commit: **`64d4931`** ("Water light on, PS4 pads, F1 menu saves at once,
  long-session memory, memory switches").
- Everything above the base is in **`arc-fixes-v2.1.patch`** (244 KB, 33 files,
  5 213 insertions). Verified: it applies clean on a fresh worktree of `64d4931`
  and reproduces this binary's tree file for file (MD5 of all 33 files).

```
git clone https://github.com/trustno1-coder/VIctory-NVIDIA && cd VIctory-NVIDIA
git checkout 64d4931
git apply arc-fixes-v2.1.patch
cargo build --release --locked -p victory --features xess
```

Two commits above the base carry the two big changes:

| commit | what |
|---|---|
| `767052d` | port of upstream **PR #546** (gilmarcs): a rest pipeline in place of a mesh pipeline before other work — this is what ends the 20–24 minute `DXGI_ERROR_DEVICE_HUNG` wall on this driver |
| `77d4f8d` | a shader address built from two computed terms (`dynamic2`), plus the offline translate harness fixes |

## What the profiles actually run

`PLAY-FAST.bat` (Fast) and `PLAY-SHARP.bat` (Sharp) differ only in switches:

```
--series-s --fps 30
VICTORY_LIBRARY_MAP=0           the Arc driver refuses the mapped library
VICTORY_AMBIENT=constant:0.3    the layer's stand-in ambient light
VICTORY_AMBIENT_AIR=0.8
VICTORY_BVH_BUILDER=0           ray passes off (see below)
VICTORY_TEXTURE_DROP_MIPS=1
VICTORY_TEXTURE_MAX_DIM=1024    Sharp only; Fast keeps the title's own scaling
VICTORY_MOUSE_CAPTURE=1
VICTORY_MOUSE_WARP=1

# Sharp only:
VICTORY_THIN=0                  mandatory with XeSS: a thin list hides the
                                command list from the upscaler
VICTORY_XESS=1
VICTORY_XESS_DIR=%~dp0xess
VICTORY_XESS_QUALITY=performance
VICTORY_TONEMAP=1
VICTORY_TONEMAP_KNEE=0.90
VICTORY_TONEMAP_LIFT=1.35
```

## Switches that do something interesting

| switch | meaning |
|---|---|
| `VICTORY_MENU_DLSS` | `quality` / `balanced` / `performance` / `ultraperformance` — the render scale, the biggest single fps lever |
| `VICTORY_TONEMAP`, `_KNEE`, `_LIFT`, `_GAIN` | the high-light shoulder; knee is where compression starts (0 = off), lift brightens mids, **gain multiplies the frame before the shoulder** and is the only honest brightness control |
| `VICTORY_XESS`, `_DIR`, `_QUALITY`, `VICTORY_XESS_AUTOEXPOSURE` | Intel XeSS in the layer, replacing the title's FidelityFX upscale calls |
| `VICTORY_THIN` | thin command lists; must be `0` with XeSS |
| `VICTORY_MESH_REST` = `bind` / `draw` / `off` | PR #546 behaviour; `bind` is the default on Intel |
| `VICTORY_BVH_BUILDER=1` | stop dropping `CS_RaytracingResolve`; the game's ray-hit shading runs. Correct picture, 1.4 fps |
| `VICTORY_DESERIALIZE_COMPUTE=1` | load cached console pipelines (experimental: they load, then their dispatches are dropped) |
| `VICTORY_WATER_LIGHT`, `VICTORY_LEAVE_OUT`, `VICTORY_ACTIVATE_RAYS` | leave specific shaders out, by name or by family |

## Measured results

| | |
|---|---|
| longest session | **77 min, 63 149 frames, 0 device removals**, ended by the player |
| Fast profile | **17.5 fps** median outdoors (221 s run), best frame 24 |
| Sharp profile | **8.7 fps** median in the dense city, 15.7–18.5 by scene outdoors |
| XeSS | 35 760 upscales in one session, all `code=0` |
| tonemap | `clip 0.0%` on day, dusk and interior frames |
| translator corpus | 2 680 console programs: `an address with two computed terms` 1 366 → **0**, tracked 1 088 → 1 308, DXIL 521 → 523 |
| ray passes on | picture correct (`mean 12.6 / clip 0.0%`), **1.4–1.5 fps**, then a device removal after 4 000–5 000 frames |

## Open problems, with the evidence

1. **Lighting.** The console's sun occlusion came from ray queries. With
   `VICTORY_BVH_BUILDER=1` the title's own resolve passes run and the picture is
   right, but at 1.4 fps: roughly 963 extra compute passes a frame. There are **no
   hardware ray-tracing instructions in the shaders at all** — of 2 680 dumped
   programs, `RayQuery` 0, `TraceRay` 0, `lib_6_x` 0 — so a ray-tracing library has
   nothing to accelerate; the game traverses its own structure in compute. Also, in
   those runs `XboxBvhBuilder.dll` was never even loaded, which means no BVH exists
   for the resolve passes to read.
2. **The fault at 4 000–5 000 frames in ray mode.** Two shapes: a command list
   failing `Close()` with `E_INVALIDARG` right after the first bind of newly compiled
   compute shaders during a decoration bake, and a plain device removal on the larger
   mode. Both land near a `mesh_rest mode=Bind` line — the controls to try are
   `VICTORY_MESH_REST=draw`, then `=off`.
3. **The pipeline library saves nothing.** Eight runs on 1 December reported
   `host pipeline library saved bytes=0` while making 1 458–1 714 pipelines each, and
   `host-pipelines.bin` has not grown. `library.rs` counts a pipeline as added only if
   `ID3D12PipelineLibrary::StorePipeline` returns success, so the Arc driver is refusing
   every store; a log line with the HRESULT is now instrumented. Consequence: every
   launch compiles ~1 500 pipelines in-frame, which is the 1.5 fps opening, and a launch
   that compiles heavily is the one that tends to end in a device removal.
   `warm`/`PRELOAD` builds 40 088 pipelines into the driver's own cache, which helps
   but does not survive as library entries.

4. **Cached console pipelines.** 979 remaining refusals of the form "a descriptor
   changed after loading" (dynamic descriptors computed in the shader). Loading works;
   the dispatches then get dropped. Reported upstream in
   [issue #4497](https://github.com/trustno1-coder/VIctory-NVIDIA/issues/4497) with the
   full twenty-reason refusal table.

## Where the discussion is

| place | what |
|---|---|
| this repo, issues #1–#4 | player reports: 16 GB machines, Win10/D3D12 shader model, washout, and a corrupt-data case |
| upstream #4497 | the translator refusals, with counts |
| `TaynanGT/Vice-Tay` #448, #457 | the cooperating fork: warm process counts, pipeline library, and the RT-on question |

## v2.2: the Intel per-PSO blob cache

### The problem it solves

`ID3D12PipelineLibrary1::LoadPipeline` cannot be trusted for a description carrying static
samplers, because their places in the driver's table differ between runs. Our
`library::pipeline` therefore skipped the library entirely for such pipelines:

```rust
let Some(library) = library().filter(|_| !STATIC_SAMPLERS.get()) else {
    MADE.fetch_add(1, Ordering::Relaxed);
    return create();          // never stored, never loaded
};
```

Nearly every pipeline in this title has static samplers, so a launch compiled 1 352–1 800 of
them (`being made` peaked at 1 780) and the frame waited on the compiler at 1.5 fps.

### What replaced it

Ported from `MRSEEO/VIctory-Intel-Arc`:

- `crates/victory-gpu/src/igdext.rs` — the real Intel extension context: `IntelExtContext::new`,
  `_INTC_D3D12_GetCachedBlob`, event markers, XMX question. Ours previously was a 27-line stub;
  `Host::intel_ext()` now builds the context from `Host::device`.
- `crates/victory-gpu/src/pipeline/blob_cache.rs` — 256 shards, `VIPSOB01` header with a BLAKE3
  key, atomic temp+rename writes, counters (`hits`, `misses`, `saved`, `rejected`, bytes).
  The key folds the pipeline name (which itself folds host settings and translation
  discriminators), the shader DXIL, the sampler descriptors, and a driver-versioned folder.
- `library::pipeline_cached` — the blob is tried first and replayed through `CachedPSO`; a
  refused blob is dropped (except on device-removed/hung, where the blob is innocent) and the
  pipeline is compiled and stored.
- All three creation paths in `pipeline/host.rs` take the blob: compute, graphics description,
  and the pipeline-state stream (`StreamCached`, `#[repr(C, align(8))]` so the appended
  `CACHED_PSO` subobject starts on a pointer boundary).

Measured over three sessions: `hits 3 906 / misses 12 / saved 12 / rejected 0`, `made 12–13`
per launch, `being made` peak 1.

### Other switches added in v2.2

| switch | default | what it does |
|---|---|---|
| `VICTORY_INTEL_CACHED_BLOB` | `auto` | `off` disables the blob cache; `only` skips the library |
| `VICTORY_INTEL_BLOB_STAGE2` | `async` | Stage-2 blob upgrade in the background |
| `VICTORY_WORLD_SINGLE_SUBMIT` | `auto` (>8 lists) | one list per `ExecuteCommandLists` |
| `VICTORY_D3D12_DRED` | — | `light` = breadcrumbs and the fault address **in a release build** |
| `VICTORY_CARD_BUFFERS_MB` | 18% of VRAM | card-resident copies of title buffers (2 042 MB on a B580) |
| `VICTORY_SWEEP` | `0` in the shipped bats | the collector of idle host copies |

### Why the sweep is off

DRED named a page fault 319 ms after the collector freed a 4 MiB window of title memory. With
the collector off the session went from 4.8 to 40.5 minutes, and the same class of fault
arrived anyway at a different address — so the collector is a trigger, not the cause. It must
come back with a per-copy last-used submission number, freed only once that submission's fence
has signalled. Until then it stays off and memory grows.

### Tests

`cargo test -p victory-gpu -p victory-shader --features xess`: 442 pass, 2 fail
(`indirect::tests::host_list_budget_starts_empty_at_each_submission`,
`indirect::tests::warp_batch_charges_every_execution`). Both predate this work, live in
`indirect.rs`, and are inherited with upstream PR #546. The upstream tests in `igdext.rs` are
gated out: they need a WARP harness (`crate::agility::create_device`) this tree does not have.

## v2.2+: optional ACES tonemap and deep diagnostics

### `VICTORY_ACES_TONEMAP=1`

The presented frame goes through `compose.rs` (a fullscreen pixel shader that lays the interface
plane over the scene plane and applies the shoulder of `VICTORY_TONEMAP`). With this switch the
filmic curve runs in front of the shoulder:

```hlsl
float3 ACESFilm(float3 x) {
    float a = 2.51; float b = 0.03;
    float c = 2.43; float d = 0.59; float e = 0.14;
    return saturate((x * (a * x + b)) / (x * (c * x + d) + e));
}
// mapped = ACESFilm(color * EXPOSURE); result = pow(mapped, 1/2.2)
```

`VICTORY_ACES_EXPOSURE` scales the input before the curve, default **0.025** as requested.
Unset (`VICTORY_ACES_TONEMAP` absent or `0`), `film()` is the identity and the shader computes
exactly what v2.2 computed — the branch is a compile-time constant in the generated HLSL.

**Read this before judging the picture:** the compose pass receives a frame the title has already
clamped to 8 bits, so linear values are in `[0, 1]`. Multiplying by 0.025 caps white at 0.025 and
the curve maps that to roughly 0.015 linear — a near-black frame. That is arithmetic, not a bug in
the switch. On this pipeline the comparable exposure is **1.0**, which is why two launchers ship:
`PLAY-ACES.bat` (0.025, the requested default) and `PLAY-ACES1.bat` (1.0, the one to compare
against `PLAY-DIAG`).

Two independent reviews confirmed the same two things: a branch inside an existing pixel shader
changes no barriers or resource states, and 0.025 on an 8-bit input will crush the frame.

### Deep diagnostics without `--features diagnostics`

- `lastseen.rs` keeps the last draw / draw indexed / dispatch / mesh dispatch (kind and size) and
  the pipeline bound in the mesh, vertex, pixel and compute stages, as plain atomics. The
  device-removed text now carries them after the fault address, so a log says what the layer was
  doing rather than only where the card stopped.
- `freed.rs` keeps the last 512 GPU ranges the collector released, with the moment and the kind,
  and explains a fault address that falls inside one (records with no length are refused, records
  older than two minutes are ignored).
- `VICTORY_D3D12_DRED=light` turns on breadcrumbs and the fault address in a release build.

### What is deliberately off by default again

`VICTORY_VIEW_HEAP_LADDER=1` re-enables probing heap sizes between 2^21 and 1,000,000; v2.2's
behaviour (2^21, else the portable million) is the default, because the heap size changes what
every translated shader clamps to. `VICTORY_VIEW_HEAP=<count>` forces one size.
`VICTORY_VIEW_HEAP_LADDER` is off, so a descriptor heap of 1,245,184 views still gets capped —
that is a known open problem, not a regression.

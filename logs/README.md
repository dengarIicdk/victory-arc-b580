# Logs behind the numbers

Each file is the run exactly as the layer wrote it, ANSI stripped and converted to UTF-8. `.gz` is the same text
compressed. Search for `fps,` for the frame lines, `mesh pipelines per frame` for the rest-pipeline counters, and
`host GPU device removed` to see whether a run ended on a fault or on a close.

| log | what it is | result |
|---|---|---|
| [vicetay-pr450-draw-852s.log](vicetay-pr450-draw-852s.log) (1.0 MB gz) | `Kal0s-design/fix/intel-mesh-rest` at `c2536e7`, `VICTORY_MESH_REST=draw`, B580, driver 32.0.101.9175 | **852 s, 0 device removals**, closed by hand; heavy scene median 3.7 fps |
| [vicetay-pr450-bind-280s.log](vicetay-pr450-bind-280s.log) (0.4 MB gz) | same build, `VICTORY_MESH_REST=bind` (the PR default) | 280 s, then removed after a cold `make ... in 7 211 ms` |
| [vicetay-pr450-lazy-639s.log](vicetay-pr450-lazy-639s.log) (0.3 MB gz) | same build as `84462d6`, `VICTORY_MESH_REST=lazy` | 639 s, then removed; heavy scene median 3.9 fps |
| [vicetay-pr450-lazy-real-216s.log](vicetay-pr450-lazy-real-216s.log) (0.4 MB gz) | `84462d6` with `VICTORY_MESH_REST=lazy` **verified in the log** (`mode=Lazy`) | 216 s, dead without a removal code; heavy median 2.9 fps |
| [vicetay-raytracing-title-crash-106s.log](vicetay-raytracing-title-crash-106s.log) (0.2 MB gz) | `84462d6` `draw` + `-RayTracing` (`VICTORY_BVH_BUILDER=1`) | 106 s, no device removal, the title itself faulted and wrote a 57 MB Breakpad dump |
| [arcintel-ours-meshunbind-226s.log](arcintel-ours-meshunbind-226s.log) (0.2 MB gz) | `MRSEEO/VIctory-Intel-Arc` at `724872b` with the mesh unbind ported in | 226 s, heavy scene 2.0-4.2 fps, removed with `0x887A0006` |

For comparison, the runs on the `trustno1-coder` base that hold 33 minutes are described with their settings in
`field-report.md` in the parent folder of this repository's project; the released binary is on the release page, and a
second B580 owner got a `DXGI_ERROR_DEVICE_HUNG` at 68 s with it.

## vicetay-draw-skip-1142s.log (30 Nov, Vice-Tay `draw`, shader step skipped)

`84462d6` built here (**without** `--features diagnostics`), `VICTORY_MESH_REST=draw`,
launched with `-SkipShaders`. Streamline/NVIDIA files removed from the machine, so no DLSS
and no interposer in the path.

| | |
|---|---|
| length | 1142 s (19.0 min), closed by hand, **no device removal** |
| fps | 201 samples: median **4.1**, best 31.6 |
| heavy frames (<6 fps) | 173 samples, median 3.9 fps / 255 ms (copies 25.0 ms, textures 1.5 ms) |
| texture queue | 201 samples: mean slots **11 371**, waiting for memory **7 356 (65%)**, largest 30 520 |

**Correction (30 Nov):** an earlier version of this table said 124 811 slots and 9% waiting. That
was our tool picking the cumulative counters further along the same log line ("slots found
uploaded already", "slots taken out as read through a table"), which only ever grow. With the
match anchored to `the queue: N slots, M of them due (the oldest written K frames ago), W waiting`
the run reads **11 371 slots / 7 356 waiting (65%)**, which agrees with @Kal0s-design's extraction
of the 852 s run (10 223 / 6 285, 61%). So both runs say the same thing: most of the queue is
waiting for the memory of slots whose textures are not there yet — memory pressure, not lookup.

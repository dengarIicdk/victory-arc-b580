#!/usr/bin/env python3
"""queue-stats.py — one table out of any VIctory log, for the Arc reports.

Answers the questions that come up in TaynanGT/Vice-Tay#448 and
trustno1-coder/VIctory-NVIDIA#2044 without hand-grepping:

  * how long the run lasted, and whether it ended on a close, a device
    removal or a title fault;
  * the fps series, with the heavy scene separated from the loading screens;
  * what the texture queue is made of: slots, slots due, slots waiting for
    the title's own memory;
  * where the frame went in the heavy frames: the card, preparing (copies and
    textures), copying back.

Usage:
    python tracker/queue-stats.py <log> [<log> ...]
    python tracker/queue-stats.py            # newest logs from both homes

Handles both encodings the layer's output lands in: UTF-8 (our own runs) and
UTF-16 from a PowerShell redirect, and strips ANSI first.
"""

import gzip
import io
import os
import re
import statistics as st
import sys

HOMES = [
    os.path.expandvars(r"%LOCALAPPDATA%\victory\logs"),
    r"Z:\PIRATKA\home-vicetay",
    r"Z:\PIRATKA\home-arcintel",
]

ANSI = re.compile(r"\x1b\[[0-9;]*m")


def read(path):
    raw = open(path, "rb").read()
    if raw[:2] in (b"\xff\xfe", b"\xfe\xff"):
        text = raw.decode("utf-16", errors="replace")
    elif raw[1:2] == b"\x00":
        text = raw.decode("utf-16-le", errors="replace")
    else:
        text = raw.decode("utf-8", errors="replace")
    # The console wraps long lines at its width, and it wraps mid-word
    # ("the que" / "ue: 434 slots"), so a joined line must not gain a space.
    # A line that does not open with a 2026-... timestamp is a continuation.
    text = ANSI.sub("", text).replace("\x00", "")
    kept = []
    for line in text.splitlines():
        line = line.strip()
        opens = len(line) > 19 and line[4] == "-" and line[10] == "T" and line[19] == "."
        if kept and not opens:
            kept[-1] += line
        else:
            kept.append(line)
    return "\n".join(kept)


def stamps(text):
    return re.findall(r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)", text)


def seconds(stamp):
    return int(stamp[11:13]) * 3600 + int(stamp[14:16]) * 60 + int(stamp[17:19])


def ending(text):
    if "host GPU device removed" in text:
        line = [l for l in text.splitlines() if "host GPU device removed" in l][0]
        code = re.findall(r"0x887A[0-9A-Fa-f]{4}", line)
        return "device removal" + (" " + ", ".join(sorted(set(code))) if code else "")
    if "title suspended" in text or "ending the title" in text:
        return "closed (title suspended)"
    if "minidump" in text or "Breakpad" in text:
        return "title faulted (Breakpad dump)"
    return "unknown"


def fps_series(text):
    out = []
    for m in re.finditer(r"([\d.]+) fps, ([\d.]+) ms/frame \(([^)]*)\)", text):
        out.append((float(m.group(1)), float(m.group(2)), m.group(3)))
    return out


def part(body, name):
    m = re.search(name + r" ([\d.]+) ms", body)
    return float(m.group(1)) if m else None


def queue(text):
    """Two phrasings carry the queue, depending on the base.

    Older bases: "textures picked by index, the queue: N slots, M of them due,
    K waiting".  Newer ones: "textures picked by index: N uploaded so far
    (MB MB), K waiting".  Both are turned into (slots, due, waiting), with the
    due field zero when the line does not carry it.
    """
    rows = []
    # Anchored exactly as the line reads, parenthetical included: the earlier
    # "[^)]*?" version could not cross "(the oldest written N frames ago)" and
    # fell through to the cumulative counters below (which only ever grow).
    for a, b, _age, c in re.findall(
        r"textures picked by index, the queue: (\d+) slots, (\d+) of them due "
        r"\(the oldest written (\d+) frames ago\), (\d+) waiting",
        text,
    ):
        rows.append((int(a), int(b), int(c)))
    if rows:
        return rows, "queue"
    for a, c in re.findall(
        r"textures picked by index: (\d+) uploaded so far \([^)]*\), (\d+) waiting", text
    ):
        rows.append((int(a), 0, int(c)))
    return rows, "uploaded/waiting"


def report(path):
    text = read(path)
    ts = stamps(text)
    name = os.path.basename(path)
    print("=" * 78)
    print(name)
    if ts:
        length = seconds(ts[-1]) - seconds(ts[0])
        print(f"  {ts[0][11:19]} - {ts[-1][11:19]}  =  {length} s ({length/60:.1f} min)")
    print(f"  ending: {ending(text)}")

    fps = fps_series(text)
    if fps:
        values = [f[0] for f in fps]
        heavy = [f for f in fps if f[0] < 6]
        print(f"  fps: {len(values)} samples, median {st.median(values):.1f}, "
              f"best {max(values):.1f}, worst {min(values):.1f}")
        if heavy:
            med = sorted(heavy, key=lambda f: f[1])[len(heavy) // 2]
            bits = [f"{med[0]:.1f} fps, {med[1]:.0f} ms/frame"]
            for label in ("copies", "textures"):
                v = part(med[2], label)
                if v is not None:
                    bits.append(f"{label} {v:.1f} ms")
            gpu = part(med[2], "on the GPU")
            back = part(med[2], "copying back")
            if gpu is not None:
                bits.append(f"card {gpu:.1f} ms")
            if back is not None:
                bits.append(f"copy-back {back:.1f} ms")
            print(f"  heavy frames (<6 fps): {len(heavy)} samples, median of these: " + ", ".join(bits))

    q, phrasing = queue(text)
    if q:
        slots = [x[0] for x in q]
        due = [x[1] for x in q]
        wait = [x[2] for x in q]
        share = 100 * st.mean(wait) / st.mean(slots) if st.mean(slots) else 0
        print(f"  texture queue ({phrasing}): {len(q)} samples, mean slots {st.mean(slots):.0f}, "
              f"due {st.mean(due):.0f}, waiting for memory {st.mean(wait):.0f} "
              f"({share:.0f}%), largest {max(slots)}")
    else:
        print("  texture queue: no 'textures picked by index' lines")


def newest(home, count=1):
    if not os.path.isdir(home):
        return []
    logs = [os.path.join(home, f) for f in os.listdir(home) if f.endswith(".log")]
    logs.sort(key=os.path.getmtime, reverse=True)
    return logs[:count]


def main(argv):
    paths = argv[1:]
    if not paths:
        for home in HOMES:
            paths.extend(newest(home))
        if not paths:
            print("no logs found; pass one or more paths")
            return 1
    for p in paths:
        if not os.path.isfile(p):
            print(f"missing: {p}")
            continue
        report(p)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

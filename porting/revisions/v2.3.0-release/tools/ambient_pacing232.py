#!/usr/bin/env python3
"""Narrow v2.3.2-dev.1 ambient readback pacing overlay. No comment code changes."""
import difflib
import re
from pathlib import Path

NAME = "Le/e/a/AmbientLight$Layer;"
METHOD = re.compile(r"(?ms)^\.method [^\n]*\n.*?^\.end method[ \t]*$")
CAPTURE = re.compile(r"(?m)^([ \t]*)invoke-virtual(/range)? (\{[^\n]+\}), Landroid/view/TextureView;->getBitmap\(Landroid/graphics/Bitmap;\)Landroid/graphics/Bitmap;[ \t]*$")
DELAY = re.compile(r"(?m)^([ \t]*)invoke-virtual(/range)? (\{[^\n]+\}), Landroid/os/Handler;->postDelayed\(Ljava/lang/Runnable;J\)Z[ \t]*$")
FIELD = ".field private static ambient232DelayMs:J\n\n"
HELPERS = """
# Measure synchronous readback on its existing UI thread. Preserve its return value.
# Slow captures back off quickly; healthy captures recover by 50 ms per sample.
.method private static ambient232Read(Landroid/view/TextureView;Landroid/graphics/Bitmap;)Landroid/graphics/Bitmap;
    .locals 8
    invoke-static {}, Landroid/os/SystemClock;->uptimeMillis()J
    move-result-wide v0
    invoke-virtual {p0, p1}, Landroid/view/TextureView;->getBitmap(Landroid/graphics/Bitmap;)Landroid/graphics/Bitmap;
    move-result-object v2
    invoke-static {}, Landroid/os/SystemClock;->uptimeMillis()J
    move-result-wide v3
    sub-long/2addr v3, v0
    const-wide/16 v5, 0x10
    cmp-long v7, v3, v5
    if-ltz v7, :ambient232_medium
    const-wide/16 v5, 0x3e8
    goto :ambient232_recover
    :ambient232_medium
    const-wide/16 v5, 0x8
    cmp-long v7, v3, v5
    if-ltz v7, :ambient232_light
    const-wide/16 v5, 0x1f4
    goto :ambient232_recover
    :ambient232_light
    const-wide/16 v5, 0x4
    cmp-long v7, v3, v5
    if-ltz v7, :ambient232_fast
    const-wide/16 v5, 0xfa
    goto :ambient232_recover
    :ambient232_fast
    const-wide/16 v5, 0x7d
    :ambient232_recover
    sget-wide v3, Le/e/a/AmbientLight$Layer;->ambient232DelayMs:J
    const-wide/16 v0, 0x32
    sub-long/2addr v3, v0
    cmp-long v7, v3, v5
    if-lez v7, :ambient232_save
    move-wide v5, v3
    :ambient232_save
    sput-wide v5, Le/e/a/AmbientLight$Layer;->ambient232DelayMs:J
    return-object v2
.end method

# Clamp only the next successful sample interval, never retry / cancellation delays.
# Retain a user's slower configured update interval.
.method private static ambient232Schedule(Landroid/os/Handler;Ljava/lang/Runnable;J)Z
    .locals 3
    sget-wide v0, Le/e/a/AmbientLight$Layer;->ambient232DelayMs:J
    cmp-long v2, p2, v0
    if-gez v2, :ambient232_original
    invoke-virtual {p0, p1, v0, v1}, Landroid/os/Handler;->postDelayed(Ljava/lang/Runnable;J)Z
    move-result v2
    return v2
    :ambient232_original
    invoke-virtual {p0, p1, p2, p3}, Landroid/os/Handler;->postDelayed(Ljava/lang/Runnable;J)Z
    move-result v2
    return v2
.end method
"""


def require(condition, message):
    if not condition:
        raise ValueError(message)


def transform(source):
    require(re.search(r"(?m)^\.class [^\n]* " + re.escape(NAME) + r"$", source), "Unexpected ambient class")
    require("ambient232" not in source, "Already patched")
    methods = list(METHOD.finditer(source))
    run = [m for m in methods if m.group().splitlines()[0].endswith(" run()V")]
    publish = [m for m in methods if m.group().splitlines()[0].endswith(" publish()V")]
    require(len(run) == len(publish) == 1, "Expected one ambient run and publish")
    require(len(CAPTURE.findall(source)) == len(CAPTURE.findall(run[0].group())) == 1,
            "Unexpected synchronous TextureView capture inventory")
    # Retain original registers, including range form, and existing exception paths.
    changed_run = CAPTURE.sub(lambda m: m[1] + "invoke-static" + (m[2] or "") + " " + m[3] +
                             ", " + NAME + "->ambient232Read(Landroid/view/TextureView;Landroid/graphics/Bitmap;)Landroid/graphics/Bitmap;",
                             run[0].group())
    # The historical publish method schedules a 350ms retry if the backdrop
    # is unavailable, and schedules 1000/config[8] after successful publication.
    # Require the two distinct calls and the successful delay calculation.
    original_publish = publish[0].group()
    delays = list(DELAY.finditer(original_publish))
    require(len(delays) == 2, "Unexpected publish scheduling inventory")
    tail = original_publish[delays[0].end():delays[1].start()]
    require(re.search(r"(?m)^\s*div-int(?:/2addr|/lit16|/lit8)?\s", tail),
            "No configured successful sample interval calculation")
    last = delays[-1]
    call = last[1] + "invoke-static" + (last[2] or "") + " " + last[3] + ", " + NAME + "->ambient232Schedule(Landroid/os/Handler;Ljava/lang/Runnable;J)Z"
    changed_publish = original_publish[:last.start()] + call + original_publish[last.end():]
    changes = [(run[0], changed_run), (publish[0], changed_publish)]
    for old, new in sorted(changes, key=lambda x: x[0].start(), reverse=True):
        source = source[:old.start()] + new + source[old.end():]
    first = re.search(r"(?m)^\.method ", source)
    require(first is not None, "Missing methods")
    source = source[:first.start()] + FIELD + source[first.start():]
    return source.rstrip() + "\n" + HELPERS


def apply(root, report):
    path = root / "e/e/a/AmbientLight$Layer.smali"
    original = path.read_text(encoding="utf-8")
    updated = transform(original)
    path.write_text(updated, encoding="utf-8")
    report.write_text("".join(difflib.unified_diff(original.splitlines(True), updated.splitlines(True),
                     fromfile="v2.3.1/" + path.name, tofile="v2.3.2-dev.1/" + path.name)), encoding="utf-8")
    print("PASS ambient overlay: only Layer.run/publish call sites and two private pacing methods changed", flush=True)

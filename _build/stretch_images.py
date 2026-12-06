#!/usr/bin/env python3
"""Responsive images for /ultimate-stretch/.

For every image the guide uses, writes AVIF + JPEG copies at 400/800/1200 px wide (never wider
than the original) to assets/stretch/img/<name>-<w>.<ext>, using macOS `sips`. Originals in
/images/ are left alone (other pages use them, and nothing is cropped). <name> is the descriptive
name from ultimate-stretch-images.json ("name"), else the original file's stem.

Writes assets/stretch/img/manifest.json: {"/images/x.jpg": {"name", "w", "h", "widths"}}.
Skips files that are already up to date.

    python3 _build/stretch_images.py [--page trigger]
"""
import json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PAGES = {"stretch": ("stretch-source.html", "assets/stretch/img", "ultimate-stretch-images.json"),
         "trigger": ("trigger-source.html", "assets/trigger/img", "ultimate-trigger-images.json")}
SOURCE, IMG, NAMES = PAGES[sys.argv[sys.argv.index("--page") + 1] if "--page" in sys.argv else "stretch"]
OUT = os.path.join(ROOT, IMG)
WIDTHS = (400, 800, 1200)
TMP = os.path.join(HERE, ".img-tmp")  # rotated copies; not served (.assetsignore excludes _build)
sys.path.insert(0, HERE)
from stretch_parse import parse


def dims(path):
    o = subprocess.run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", path], capture_output=True, text=True).stdout
    return int(re.search(r"pixelWidth: (\d+)", o).group(1)), int(re.search(r"pixelHeight: (\d+)", o).group(1))


def exif_orientation(path):
    """EXIF orientation (1 = upright) from a JPEG's APP1 block; 1 if absent."""
    import struct
    with open(path, "rb") as f:
        d = f.read(131072)
    i = d.find(b"Exif\0\0")
    if i < 0:
        return 1
    t = i + 6
    le = d[t:t + 2] == b"II"
    u16 = lambda o: struct.unpack("<H" if le else ">H", d[o:o + 2])[0]
    u32 = lambda o: struct.unpack("<I" if le else ">I", d[o:o + 4])[0]
    ifd = t + u32(t + 4)
    for k in range(u16(ifd)):
        e = ifd + 2 + 12 * k
        if u16(e) == 0x0112:
            return u16(e + 8)
    return 1


ROT = {3: 180, 6: 90, 8: 270}


def clear_orientation(path):
    """Set a JPEG's EXIF orientation to 1 in place, for files whose pixels are already upright."""
    import struct
    with open(path, "r+b") as f:
        d = f.read(131072)
        i = d.find(b"Exif\0\0")
        if i < 0:
            return
        t = i + 6
        le = d[t:t + 2] == b"II"
        fmt = "<" if le else ">"
        ifd = t + struct.unpack(fmt + "I", d[t + 4:t + 8])[0]
        for k in range(struct.unpack(fmt + "H", d[ifd:ifd + 2])[0]):
            e = ifd + 2 + 12 * k
            if struct.unpack(fmt + "H", d[e:e + 2])[0] == 0x0112:
                f.seek(e + 8)
                f.write(struct.pack(fmt + "H", 1))


def upright(path, tmpdir):
    """A copy with the EXIF rotation applied to the pixels (browsers ignore it once converted)."""
    o = exif_orientation(path) if path.lower().endswith((".jpg", ".jpeg")) else 1
    if o not in ROT:
        return path, False
    out = os.path.join(tmpdir, os.path.basename(path) + ".png")
    if not os.path.exists(out) or os.path.getmtime(out) < os.path.getmtime(path):
        subprocess.run(["sips", "-s", "format", "png", "-r", str(ROT[o]), path, "--out", out], check=True, capture_output=True)
    return out, True


def stem(src):
    return re.sub(r"[^a-z0-9]+", "-", os.path.splitext(os.path.basename(src))[0].lower()).strip("-")


def main():
    blocks = parse(open(os.path.join(HERE, SOURCE), encoding="utf-8").read())
    srcs = []
    for b in blocks:
        if b["t"] == "img" and b["src"] not in srcs:
            srcs.append(b["src"])
        if b["t"] in ("p", "list"):
            for h in [b["html"]] if b["t"] == "p" else b["items"]:
                for m in re.findall(r'href="(/images/[^"]+\.(?:jpe?g|png|webp))"', h, re.I):
                    if m not in srcs:
                        srcs.append(m)
    meta = json.load(open(os.path.join(HERE, NAMES), encoding="utf-8")) \
        if os.path.exists(os.path.join(HERE, NAMES)) else {}
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(TMP, exist_ok=True)
    manifest, made = {}, 0
    for src in srcs:
        if src.lower().endswith(".gif"):          # animated: served as is (converting would freeze it)
            continue
        orig = os.path.join(ROOT, src.lstrip("/"))
        path, rotated = upright(orig, TMP)
        name = (meta.get(src) or {}).get("name") or stem(src)
        w, h = dims(path)
        widths = [x for x in WIDTHS if x < w] + [min(w, WIDTHS[-1])]
        widths = sorted(set(widths))
        for x in widths:
            for ext, fmt, q in (("avif", "avif", "55"), ("jpg", "jpeg", "72")):
                out = os.path.join(OUT, f"{name}-{x}.{ext}")
                if os.path.exists(out) and os.path.getmtime(out) >= os.path.getmtime(path) and not rotated:
                    continue
                cmd = ["sips", "-s", "format", fmt, "-s", "formatOptions", q]
                if x < w:
                    cmd += ["--resampleWidth", str(x)]
                subprocess.run(cmd + [path, "--out", out], check=True, capture_output=True)
                if rotated and ext == "jpg":
                    clear_orientation(out)
                made += 1
        manifest[src] = {"name": name, "w": w, "h": h, "widths": widths}
    with open(os.path.join(OUT, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=1)
    print(f"{len(manifest)} images, {made} files written")


if __name__ == "__main__":
    main()

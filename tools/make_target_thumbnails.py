#!/usr/bin/env python3
"""
Make thumbnail images for the targets in data/targets.json, cut from the
direct-image RGB HiPS tiles (hips/direct_rgb).

Each thumbnail is a north-up, east-left gnomonic (TAN) cut-out centred on the
target, written to data/thumbs/<slug>.jpg. The viewer looks there by
default; a target's "thumbnail" field in targets.json overrides the path.

Usage (from the repository root):
    pip install astropy-healpix pillow numpy
    python3 tools/make_target_thumbnails.py [--size 12] [--px 160] [--force]

  --size   field of view of the thumbnail, arcsec   (default 12; or per target
           via "thumb_size_arcsec" in targets.json)
  --px     thumbnail width/height in pixels          (default 160)
  --force  overwrite existing thumbnails
"""
import argparse, json, os, re
import numpy as np
from PIL import Image
from astropy_healpix import HEALPix
import astropy.units as u

HERE = os.path.dirname(os.path.abspath(__file__))
PUBLIC = os.path.join(HERE, "..")   # the site is the repository root
HIPS = os.path.join(PUBLIC, "hips", "direct_rgb")
TARGETS = os.path.join(PUBLIC, "data", "targets.json")
THUMBS = os.path.join(PUBLIC, "data", "thumbs")
TILE = 512           # HiPS tile width (hips_tile_width)
TILE_BITS = 9        # log2(TILE)


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def hips_max_order():
    with open(os.path.join(HIPS, "properties")) as f:
        for line in f:
            m = re.match(r"\s*hips_order\s*=\s*(\d+)", line)
            if m:
                return int(m.group(1))
    return 10


def deinterleave(v):
    """Nested index inside a tile -> (x, y) via bit de-interleaving."""
    x = np.zeros_like(v); y = np.zeros_like(v)
    for b in range(TILE_BITS):
        x |= ((v >> (2 * b)) & 1) << b
        y |= ((v >> (2 * b + 1)) & 1) << b
    return x, y


_cache = {}
def load_tile(order, npix):
    key = (order, npix)
    if key not in _cache:
        path = os.path.join(HIPS, f"Norder{order}", f"Dir{(npix // 10000) * 10000}", f"Npix{npix}.png")
        _cache[key] = np.asarray(Image.open(path).convert("RGBA")) if os.path.exists(path) else None
    return _cache[key]


def cutout(ra0, dec0, size_arcsec, n, order, oversample=3):
    """North-up TAN cut-out sampled from HiPS tiles at `order`.
    Returns (image, fraction of pixels covered)."""
    m = n * oversample
    s = np.radians(size_arcsec / 3600.0 / m)
    j, i = np.mgrid[0:m, 0:m]
    xi = -(i - (m - 1) / 2.0) * s          # east to the left
    eta = -(j - (m - 1) / 2.0) * s         # north up
    d0 = np.radians(dec0)
    den = np.cos(d0) - eta * np.sin(d0)
    ra = ra0 + np.degrees(np.arctan2(xi, den))
    dec = np.degrees(np.arctan2(np.sin(d0) + eta * np.cos(d0), np.hypot(xi, den)))

    hp = HEALPix(nside=2 ** (order + TILE_BITS), order="nested")
    ip = hp.lonlat_to_healpix(ra.ravel() * u.deg, dec.ravel() * u.deg).astype(np.int64)
    tiles = ip >> (2 * TILE_BITS)
    x, y = deinterleave(ip & ((1 << (2 * TILE_BITS)) - 1))
    # HiPS PNG layout (checked against a bright star): column = y, row = x.
    col, row = y, x
    out = np.zeros((m * m, 3), np.uint8)
    covered = np.zeros(m * m, bool)
    for t in np.unique(tiles):
        img = load_tile(order, int(t))
        if img is None:
            continue
        sel = tiles == t
        px = img[row[sel], col[sel]]
        out[sel] = px[:, :3]
        covered[sel] = px[:, 3] > 0          # transparent = outside the survey footprint
    im = Image.fromarray(out.reshape(m, m, 3)).resize((n, n), Image.LANCZOS)
    return im, covered.mean()


def no_data(n):
    """Dark placeholder for targets outside the survey footprint."""
    from PIL import ImageDraw
    im = Image.new("RGB", (n, n), (12, 14, 20))
    d = ImageDraw.Draw(im)
    d.line([(0, 0), (n, n)], fill=(40, 44, 56), width=2)
    d.line([(0, n), (n, 0)], fill=(40, 44, 56), width=2)
    d.rectangle([n * 0.22, n * 0.4, n * 0.78, n * 0.6], fill=(12, 14, 20))
    d.text((n / 2, n / 2), "no data", fill=(150, 160, 178), anchor="mm")
    return im


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--size", type=float, default=12.0)
    ap.add_argument("--px", type=int, default=160)
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()

    with open(TARGETS) as f:
        doc = json.load(f)
    targets = doc.get("targets", []) if isinstance(doc, dict) else doc
    made = 0
    os.makedirs(THUMBS, exist_ok=True)
    top = hips_max_order()

    for t in targets:
        name = t["name"]
        out = os.path.join(THUMBS, slug(name) + ".jpg")
        if os.path.exists(out) and not a.force:
            print(f"{name}: exists, skipped ({out})")
            continue
        size = float(t.get("thumb_size_arcsec", a.size))
        # Deepest order with (nearly) full coverage at this position.
        found = None
        for order in range(top, 2, -1):
            im, cov = cutout(float(t["ra"]), float(t["dec"]), size, a.px, order)
            if cov > 0.95:
                found = order
                break
        rel = os.path.relpath(out, os.path.join(HERE, ".."))
        if found is None:
            no_data(a.px).save(out, quality=88)
            made += 1
            print(f"{name}: NO DATA at RA {t['ra']}, Dec {t['dec']} (outside the HiPS footprint) -> placeholder {rel}")
            continue
        im.save(out, quality=88)
        note = "" if found == top else f"  (deepest available here; survey max is order {top})"
        made += 1
        print(f"{name}: order {found}, {size:g}\" -> {rel}{note}")

    # Stamp targets.json so the viewer asks browsers for the new images
    # (thumbnail URLs get ?v=<thumbs_version>, avoiding stale cached copies).
    if made and isinstance(doc, dict):
        import datetime
        doc["thumbs_version"] = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d%H%M%S")
        with open(TARGETS, "w") as f:
            json.dump(doc, f, indent=2, ensure_ascii=False)
            f.write("\n")
        print(f"targets.json: thumbs_version = {doc['thumbs_version']}")


if __name__ == "__main__":
    main()

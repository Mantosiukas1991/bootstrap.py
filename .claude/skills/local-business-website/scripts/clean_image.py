"""Prepare a photo for a website: strip all metadata, resize, and save under an SEO file name.

Re-creates the image from its pixels only, so EXIF (camera, GPS, dates), IPTC, XMP,
Photoshop blocks, ICC profiles and comments are all dropped.

Usage:
  python -I clean_image.py SRC OUT_DIR NAME [--max 1600] [--og] [--crop L,T,R,B]

  NAME   SEO file name without extension, e.g. bumper-repair-burton-before-after
  --max  longest side in pixels (default 1600; smaller images are never upscaled)
  --og   also write NAME-og.jpg at 1200x630 (centre crop) for social sharing
  --crop crop box in source pixels first, e.g. to cut one panel out of a collage

Writes OUT_DIR/NAME.webp (quality 82) and prints the sizes and any metadata left (should be none).
Run with python -I when SRC came from the web or a user upload.
"""
import argparse
import pathlib

from PIL import Image


def clean(im):
    im = im.convert("RGB")
    fresh = Image.new("RGB", im.size)
    fresh.paste(im)
    return fresh


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("out_dir")
    ap.add_argument("name")
    ap.add_argument("--max", type=int, default=1600)
    ap.add_argument("--og", action="store_true")
    ap.add_argument("--crop")
    a = ap.parse_args()

    out = pathlib.Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    src = Image.open(a.src)
    print("source:", src.size, "metadata keys:", sorted(src.info), "exif tags:", len(src.getexif()))
    im = clean(src)
    if a.crop:
        im = im.crop(tuple(int(v) for v in a.crop.split(",")))
    if max(im.size) > a.max:
        im.thumbnail((a.max, a.max), Image.LANCZOS)

    webp = out / f"{a.name}.webp"
    im.save(webp, quality=82, method=6)
    check = Image.open(webp)
    left = [k for k in check.info if k not in ("loop", "background")]
    print("wrote", webp, check.size, "metadata left:", left or "none", "exif:", len(check.getexif()))

    if a.og:
        w, h = im.size
        target = 1200 / 630
        if w / h > target:
            nw = round(h * target)
            box = ((w - nw) // 2, 0, (w - nw) // 2 + nw, h)
        else:
            nh = round(w / target)
            box = (0, (h - nh) // 2, w, (h - nh) // 2 + nh)
        og = im.crop(box).resize((1200, 630), Image.LANCZOS)
        ogp = out / f"{a.name}-og.jpg"
        og.save(ogp, quality=85, optimize=True, progressive=True)
        print("wrote", ogp, og.size)


if __name__ == "__main__":
    main()

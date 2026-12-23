#!/usr/bin/env python3
"""Makes a poster from a photo: scaled photo, coloured band, title. Prints the code the print shop needs."""
import argparse
import sys
import zlib

from PIL import Image, ImageDraw, ImageFont, ImageOps

STYLES = {"plain": ("white", "black"), "sepia": ("#f1dfc0", "#4a3214"), "night": ("#10142a", "#e8e8ff")}


def main():
    p = argparse.ArgumentParser(description="Make a poster from a photo.")
    p.add_argument("photo")
    p.add_argument("output", help="where to write the PNG")
    p.add_argument("--title", required=True, help="up to 40 characters")
    p.add_argument("--style", choices=STYLES, default="plain")
    p.add_argument("--width", type=int, default=800, help="200 to 2000 pixels")
    a = p.parse_args()
    if len(a.title) > 40:
        sys.exit("The title is too long: 40 characters is the limit.")
    if not 200 <= a.width <= 2000:
        sys.exit("The width has to be between 200 and 2000 pixels.")
    try:
        photo = Image.open(a.photo).convert("RGB")
    except OSError:
        sys.exit("That file is not a photo I can read.")
    paper, ink = STYLES[a.style]
    if a.style == "sepia":
        photo = ImageOps.colorize(ImageOps.grayscale(photo), "#2b1d0e", "#f7e7c9")
    if a.style == "night":
        photo = ImageOps.colorize(ImageOps.grayscale(photo), "#05060f", "#9fb4ff")
    photo = photo.resize((a.width, max(1, photo.height * a.width // photo.width)))
    band = max(48, a.width // 8)
    poster = Image.new("RGB", (a.width, photo.height + band), paper)
    poster.paste(photo)
    font = ImageFont.load_default(band * 0.45)
    ImageDraw.Draw(poster).text((a.width / 2, photo.height + band / 2), a.title, ink, font, anchor="mm")
    poster.save(a.output, "PNG")
    code = zlib.crc32(repr((a.title, a.style, a.width)).encode() + photo.tobytes())
    print(f"Print code: POSTER-{code:08X}")


main()

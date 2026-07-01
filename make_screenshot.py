#!/usr/bin/env python3
"""Generate a 1280x800 store screenshot/promo for Detour Reader."""
from PIL import Image, ImageDraw, ImageFont

W, H = 1280, 800
BG = (243, 244, 246)       # light gray
INDIGO = (236, 112, 31)    # #EC701F orange (kept var name for brevity)
DARK = (31, 41, 55)
GRAY = (107, 114, 128)


def load_font(size, bold=False):
    paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ]
    for p in paths:
        try:
            return ImageFont.truetype(p, size)
        except OSError:
            continue
    return ImageFont.load_default()


def center(draw, text, font, cx, y, fill):
    bbox = draw.textbbox((0, 0), text, font=font)
    w = bbox[2] - bbox[0]
    draw.text((cx - w / 2, y), text, font=font, fill=fill)


def main():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    # App icon, enlarged.
    icon = Image.open("icon128.png").convert("RGBA").resize((180, 180), Image.LANCZOS)
    img.paste(icon, (W // 2 - 90, 120), icon)

    center(d, "Detour Reader", load_font(72, bold=True), W // 2, 330, DARK)
    center(d, "Open any page in archive.today — in one click.",
           load_font(34), W // 2, 430, GRAY)

    # Flow chips: This page  →  archive.today
    chip_font = load_font(30, bold=True)
    y = 540
    chips = ["This page", "archive.today"]
    boxw, boxh, gap = 320, 90, 120
    total = boxw * 2 + gap
    x0 = W // 2 - total // 2
    positions = [x0, x0 + boxw + gap]
    for (cx, label) in zip(positions, chips):
        d.rounded_rectangle([cx, y, cx + boxw, y + boxh], radius=18,
                            fill=(255, 255, 255), outline=INDIGO, width=3)
        bbox = d.textbbox((0, 0), label, font=chip_font)
        tw = bbox[2] - bbox[0]
        d.text((cx + boxw / 2 - tw / 2, y + boxh / 2 - 20), label,
               font=chip_font, fill=INDIGO)

    # Arrow between chips.
    ay = y + boxh // 2
    ax0 = x0 + boxw + 25
    ax1 = x0 + boxw + gap - 25
    d.line([(ax0, ay), (ax1, ay)], fill=INDIGO, width=8)
    d.polygon([(ax1 + 18, ay), (ax1 - 6, ay - 16), (ax1 - 6, ay + 16)], fill=INDIGO)

    center(d, "Jumps to the newest snapshot, or archives it fresh if none exists.",
           load_font(26), W // 2, 690, GRAY)

    img.save("screenshot-1280x800.png")
    print("wrote screenshot-1280x800.png")


if __name__ == "__main__":
    main()

import io
import json
import math
import os
import urllib.request
from PIL import Image, ImageDraw, ImageFont, ImageOps

BG = (7, 5, 9)          # #070509
CARD = (16, 10, 20)     # #100a14
HOTPINK = (255, 42, 133) # #ff2a85
BLUSH = (255, 102, 178)  # #ff66b2
SOFTPINK = (255, 214, 235)
WHITE = (255, 255, 255)

HEADERS = {"User-Agent": "Mozilla/5.0"}

def load_font(size: int, bold: bool = False):
    candidates = (
        [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        ]
        if bold
        else [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        ]
    )
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()

def fetch_image(url: str):
    if not url:
        return None
    try:
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=15) as resp:
            return Image.open(io.BytesIO(resp.read())).convert("RGB")
    except Exception:
        return None

def fit_cover(img: Image.Image, target_w: int, target_h: int, focus_y: float = 0.2):
    return ImageOps.fit(img, (target_w, target_h), method=Image.Resampling.LANCZOS, centering=(0.5, focus_y))

def draw_rounded_card(width: int, height: int):
    canvas = Image.new("RGB", (width, height), BG)
    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle([1, 1, width - 2, height - 2], radius=14, fill=CARD, outline=HOTPINK, width=2)
    return canvas, draw

def render_poster_grid(items, title: str, badge_fn, out_path: str):
    cols = 4
    tile_w, tile_h = 135, 202
    gap = 12
    pad_x, pad_top, pad_bottom = 20, 54, 20

    rows = max(1, math.ceil(len(items) / cols))
    width = pad_x * 2 + cols * tile_w + (cols - 1) * gap
    height = pad_top + rows * tile_h + (rows - 1) * gap + pad_bottom

    canvas, draw = draw_rounded_card(width, height)
    title_font = load_font(18, bold=True)
    badge_font = load_font(12, bold=True)

    # Header
    draw.text((pad_x, 18), f"✦ {title.upper()}", fill=WHITE, font=title_font)
    count_text = str(len(items))
    draw.text((width - pad_x - 24, 20), count_text, fill=BLUSH, font=badge_font)
    draw.line([(pad_x, 44), (width - pad_x, 44)], fill=(255, 42, 133), width=1)

    if not items:
        draw.text((pad_x, pad_top + 20), "No anime found.", fill=SOFTPINK, font=badge_font)
        canvas.save(out_path, "PNG")
        return

    for idx, item in enumerate(items):
        r, c = divmod(idx, cols)
        x = pad_x + c * (tile_w + gap)
        y = pad_top + r * (tile_h + gap)

        poster = fetch_image(item.get("image", ""))
        if poster:
            poster = fit_cover(poster, tile_w, tile_h, focus_y=0.15)
            canvas.paste(poster, (x, y))
        else:
            draw.rectangle([x, y, x + tile_w, y + tile_h], fill=(26, 12, 30))

        # Pink border around poster
        draw.rectangle([x, y, x + tile_w - 1, y + tile_h - 1], outline=HOTPINK, width=1)

        # Corner badge
        badge = badge_fn(item)
        if badge:
            bbox = draw.textbbox((0, 0), badge, font=badge_font)
            bw, bh = bbox[2] - bbox[0] + 10, bbox[3] - bbox[1] + 6
            bx, by = x + tile_w - bw - 5, y + 5
            draw.rounded_rectangle([bx, by, bx + bw, by + bh], radius=4, fill=BG, outline=HOTPINK, width=1)
            draw.text((bx + 5, by + 2), badge, fill=SOFTPINK, font=badge_font)

    canvas.save(out_path, "PNG")

def render_3x3(items, out_path: str):
    cols = 3
    tile = 180
    gap = 10
    pad_x, pad_top, pad_bottom = 20, 54, 20

    width = pad_x * 2 + cols * tile + (cols - 1) * gap
    height = pad_top + cols * tile + (cols - 1) * gap + pad_bottom

    canvas, draw = draw_rounded_card(width, height)
    title_font = load_font(18, bold=True)

    # Centered Header
    header = "✦ 3×3 FAVORITES ✦"
    bbox = draw.textbbox((0, 0), header, font=title_font)
    tw = bbox[2] - bbox[0]
    draw.text(((width - tw) // 2, 18), header, fill=WHITE, font=title_font)
    draw.line([(pad_x, 44), (width - pad_x, 44)], fill=HOTPINK, width=1)

    for idx, item in enumerate(items[:9]):
        r, c = divmod(idx, cols)
        x = pad_x + c * (tile + gap)
        y = pad_top + r * (tile + gap)

        poster = fetch_image(item.get("image", ""))
        if poster:
            poster = fit_cover(poster, tile, tile, focus_y=0.18)
            canvas.paste(poster, (x, y))
        else:
            draw.rectangle([x, y, x + tile, y + tile], fill=(26, 12, 30))

        draw.rectangle([x, y, x + tile - 1, y + tile - 1], outline=HOTPINK, width=1)

    canvas.save(out_path, "PNG")

def main():
    os.makedirs("assets", exist_ok=True)
    with open("mal-data.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    render_poster_grid(
        data.get("watching", []),
        "Watching This Season",
        lambda a: f"EP {a['watched']}" if a.get("watched") else "WATCH",
        "assets/watching.png",
    )
    render_poster_grid(
        data.get("completed", [])[:12],
        "Last Completed Anime",
        lambda a: f"★ {a['score']}" if a.get("score") else "DONE",
        "assets/completed.png",
    )
    render_3x3(
        data.get("favorites3x3", []),
        "assets/3x3.png",
    )
    print("Generated assets/watching.png, assets/completed.png, and assets/3x3.png")

if __name__ == "__main__":
    main()

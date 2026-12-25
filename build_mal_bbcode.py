import io
import json
import os
import re
import urllib.request
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

CARD = (16, 10, 20, 255)
HOTPINK = (255, 42, 133, 255)
BLUSH = (255, 102, 178, 255)
SOFTPINK = (255, 214, 235, 255)
WHITE = (255, 255, 255, 255)
HEADERS = {"User-Agent": "Mozilla/5.0"}

BASE_URL = "https://godbrand69.github.io/mal-profile"
MAL_USER = "GodBrandxDD"


def load_font(size: int, bold: bool = True):
    paths = (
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
    for p in paths:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def fetch_hd_image(url: str):
    if not url:
        return None
    # Strip MAL thumbnail resize path & query string, then try high-res "l.jpg" first
    base = re.sub(r"/r/\d+x\d+/", "/", url).split("?")[0]
    candidates = []
    if base.endswith(".jpg") and not base.endswith("l.jpg"):
        candidates.append(base[:-4] + "l.jpg")
    candidates.extend([base, url])

    for u in candidates:
        try:
            req = urllib.request.Request(u, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=15) as resp:
                return Image.open(io.BytesIO(resp.read())).convert("RGBA")
        except Exception:
            continue
    return None


def round_corners(im: Image.Image, radius: int):
    mask = Image.new("L", im.size, 0)
    draw = ImageDraw.Draw(mask)
    draw.rounded_rectangle([0, 0, im.size[0] - 1, im.size[1] - 1], radius=radius, fill=255)
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.paste(im, (0, 0), mask)
    return out


def draw_sparkle(draw: ImageDraw.ImageDraw, cx: int, cy: int, size: int, color=HOTPINK):
    pts = [
        (cx, cy - size),
        (cx + size * 0.28, cy - size * 0.28),
        (cx + size, cy),
        (cx + size * 0.28, cy + size * 0.28),
        (cx, cy + size),
        (cx - size * 0.28, cy + size * 0.28),
        (cx - size, cy),
        (cx - size * 0.28, cy - size * 0.28),
    ]
    draw.polygon(pts, fill=color)


def draw_shot_glass(draw: ImageDraw.ImageDraw, cx: int, cy: int):
    glass = [(cx - 10, cy - 12), (cx + 10, cy - 12), (cx + 7, cy + 12), (cx - 7, cy + 12)]
    liquid = [(cx - 7, cy - 1), (cx + 7, cy - 1), (cx + 6, cy + 10), (cx - 6, cy + 10)]
    draw.polygon(liquid, fill=HOTPINK)
    draw.polygon(glass, outline=SOFTPINK, width=2)
    draw.line([(cx - 6, cy + 9), (cx + 6, cy + 9)], fill=BLUSH, width=2)


def draw_demon_horns(draw: ImageDraw.ImageDraw, cx: int, top_y: int):
    left_horn = [
        (cx - 68, top_y + 28),
        (cx - 88, top_y + 10),
        (cx - 96, top_y - 2),
        (cx - 70, top_y + 10),
        (cx - 50, top_y + 26),
    ]
    right_horn = [
        (cx + 68, top_y + 28),
        (cx + 88, top_y + 10),
        (cx + 96, top_y - 2),
        (cx + 70, top_y + 10),
        (cx + 50, top_y + 26),
    ]
    draw.polygon(left_horn, fill=HOTPINK, outline=BLUSH)
    draw.polygon(right_horn, fill=HOTPINK, outline=BLUSH)


def make_main_title_banner(out_path: str):
    w, h = 720, 128
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow)
    font = load_font(56, bold=True)

    text = "GODBRAND"
    bbox = gdraw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    tx, ty = (w - tw) // 2, 42

    draw_demon_horns(gdraw, w // 2, 14)
    gdraw.text((tx, ty), text, fill=HOTPINK, font=font)
    glow = glow.filter(ImageFilter.GaussianBlur(radius=8))

    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    canvas.alpha_composite(glow)
    draw = ImageDraw.Draw(canvas)

    draw_demon_horns(draw, w // 2, 14)
    draw.text((tx, ty), text, fill=WHITE, font=font)

    draw_shot_glass(draw, tx - 42, ty + 32)
    draw_shot_glass(draw, tx + tw + 42, ty + 32)
    draw_sparkle(draw, tx - 78, ty + 20, 9, BLUSH)
    draw_sparkle(draw, tx + tw + 78, ty + 20, 9, BLUSH)
    draw_sparkle(draw, w // 2, 18, 7, SOFTPINK)

    canvas.save(out_path, "PNG")


def make_section_header(title: str, out_path: str, icon: str = "shot"):
    w, h = 720, 62
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow)
    font = load_font(26, bold=True)

    bbox = gdraw.textbbox((0, 0), title, font=font)
    tw = bbox[2] - bbox[0]
    tx, ty = (w - tw) // 2, 12

    gdraw.text((tx, ty), title, fill=HOTPINK, font=font)
    glow = glow.filter(ImageFilter.GaussianBlur(radius=5))

    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    canvas.alpha_composite(glow)
    draw = ImageDraw.Draw(canvas)

    draw.text((tx, ty), title, fill=WHITE, font=font)

    if icon == "shot":
        draw_shot_glass(draw, tx - 34, 28)
        draw_shot_glass(draw, tx + tw + 34, 28)
    else:
        draw_sparkle(draw, tx - 28, 28, 10, HOTPINK)
        draw_sparkle(draw, tx + tw + 28, 28, 10, HOTPINK)

    draw.line([(tx - 55, 54), (tx + tw + 55, 54)], fill=HOTPINK, width=3)
    canvas.save(out_path, "PNG")


def make_hd_grid(items, out_path: str, per_row: int = 5):
    """Renders a crisp HD composite PNG with clean rounded posters and zero badges."""
    tile_w, tile_h = 200, 300
    gap_x, gap_y = 18, 18
    pad_x, pad_y = 20, 12
    stagger = 45  # Subtle brick offset when both rows are full

    if not items:
        canvas = Image.new("RGBA", (720, 80), (0, 0, 0, 0))
        draw = ImageDraw.Draw(canvas)
        font = load_font(22, bold=False)
        draw.text((220, 26), "No anime listed right now.", fill=SOFTPINK, font=font)
        canvas.save(out_path, "PNG")
        return

    rows = [items[i : i + per_row] for i in range(0, len(items), per_row)]
    max_cols = min(per_row, len(items))
    full_row_w = max_cols * tile_w + (max_cols - 1) * gap_x
    use_stagger = len(rows) > 1 and all(len(r) == per_row for r in rows)

    canvas_w = full_row_w + pad_x * 2 + (stagger if use_stagger else 0)
    canvas_h = len(rows) * tile_h + (len(rows) - 1) * gap_y + pad_y * 2

    canvas = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))

    for r_idx, row in enumerate(rows):
        row_w = len(row) * tile_w + (len(row) - 1) * gap_x
        if use_stagger:
            start_x = pad_x + (stagger if r_idx % 2 == 1 else 0)
        else:
            # Cleanly center partial rows (e.g., 5 on top, 2 centered below)
            start_x = (canvas_w - row_w) // 2

        y = pad_y + r_idx * (tile_h + gap_y)

        for c_idx, item in enumerate(row):
            x = start_x + c_idx * (tile_w + gap_x)
            tile = Image.new("RGBA", (tile_w, tile_h), CARD)
            poster = fetch_hd_image(item.get("image", ""))
            if poster:
                poster = ImageOps.fit(poster, (tile_w, tile_h), method=Image.Resampling.LANCZOS, centering=(0.5, 0.15))
                poster = poster.filter(ImageFilter.UnsharpMask(radius=1.0, percent=110, threshold=2))
                tile.paste(poster, (0, 0))

            tile = round_corners(tile, radius=14)
            tdraw = ImageDraw.Draw(tile)
            tdraw.rounded_rectangle([0, 0, tile_w - 1, tile_h - 1], radius=14, outline=HOTPINK, width=3)
            canvas.paste(tile, (x, y), tile)

    canvas.save(out_path, "PNG")


def make_3x3(items, out_path: str):
    cols, tile, gap, pad = 3, 240, 12, 18
    w = pad * 2 + cols * tile + (cols - 1) * gap
    h = pad * 2 + cols * tile + (cols - 1) * gap
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle([1, 1, w - 2, h - 2], radius=18, fill=CARD, outline=HOTPINK, width=3)

    for idx, item in enumerate(items[:9]):
        r, c = divmod(idx, cols)
        x, y = pad + c * (tile + gap), pad + r * (tile + gap)
        poster = fetch_hd_image(item.get("image", ""))
        if poster:
            poster = ImageOps.fit(poster, (tile, tile), method=Image.Resampling.LANCZOS, centering=(0.5, 0.18))
            poster = poster.filter(ImageFilter.UnsharpMask(radius=1.0, percent=110, threshold=2))
            poster = round_corners(poster, radius=10)
            canvas.paste(poster, (x, y), poster)
        draw.rounded_rectangle([x, y, x + tile - 1, y + tile - 1], radius=10, outline=HOTPINK, width=2)

    canvas.save(out_path, "PNG")


def convert_footer_webp():
    src = "assets/footerimg.webp"
    dst = "assets/footerimg.gif"
    if not os.path.exists(src):
        return f"{BASE_URL}/assets/footerimg.webp"
    try:
        im = Image.open(src)
        frames, durations = [], []
        for i in range(getattr(im, "n_frames", 1)):
            im.seek(i)
            frames.append(im.convert("RGBA"))
            durations.append(im.info.get("duration", 80))
        frames[0].save(
            dst,
            save_all=True,
            append_images=frames[1:],
            loop=0,
            duration=durations,
            disposal=2,
        )
        return f"{BASE_URL}/assets/footerimg.gif"
    except Exception:
        return f"{BASE_URL}/assets/footerimg.webp"


def main():
    os.makedirs("assets", exist_ok=True)
    with open("mal-data.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    watching = data.get("watching", [])[:10]
    completed = data.get("completed", [])[:10]
    favs = data.get("favorites3x3", [])

    make_main_title_banner("assets/header_title.png")
    make_section_header("WATCHING THIS SEASON", "assets/header_watching.png", icon="shot")
    make_section_header("LAST COMPLETED ANIME", "assets/header_completed.png", icon="sparkle")
    make_section_header("3×3 FAVORITES", "assets/header_3x3.png", icon="shot")

    make_hd_grid(watching, "assets/watching_grid.png", per_row=5)
    make_hd_grid(completed, "assets/completed_grid.png", per_row=5)
    make_3x3(favs, "assets/3x3.png")
    footer_url = convert_footer_webp()

    bbcode = f"""[center]
[img]{BASE_URL}/assets/heroimage.png[/img]

[img]{BASE_URL}/assets/header_title.png[/img]
[size=95][color=#ffd6eb][i]Late-night anime rot, questionable taste, and zero sleep.[/i][/color][/size]
[size=90][color=#ff66b2]✦ Pour a glass and judge my list ✦[/color][/size]

[img]{BASE_URL}/assets/header_watching.png[/img]
[url=https://myanimelist.net/animelist/{MAL_USER}?status=1][img]{BASE_URL}/assets/watching_grid.png[/img][/url]

[img]{BASE_URL}/assets/header_completed.png[/img]
[url=https://myanimelist.net/animelist/{MAL_USER}?status=2][img]{BASE_URL}/assets/completed_grid.png[/img][/url]

[img]{BASE_URL}/assets/header_3x3.png[/img]
[url={BASE_URL}/][img]{BASE_URL}/assets/3x3.png[/img][/url]

[color=#ff2a85]✦ ━━━━━━━━━━━━━━━ ✦[/color]

[img]{footer_url}[/img]

[size=80][color=#ff66b2]GODBRAND • auto-synced via GitHub Actions[/color][/size]
[/center]
"""

    with open("mal-bbcode.txt", "w", encoding="utf-8") as f:
        f.write(bbcode)
    print("Built HD grids (zero badges), headers, 3x3.png, and zero-maintenance mal-bbcode.txt")


if __name__ == "__main__":
    main()

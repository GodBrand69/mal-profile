import io
import json
import os
import urllib.request
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

BG = (7, 5, 9, 255)
CARD = (16, 10, 20, 255)
HOTPINK = (255, 42, 133, 255)
BLUSH = (255, 102, 178, 255)
SOFTPINK = (255, 214, 235, 255)
WHITE = (255, 255, 255, 255)
HEADERS = {"User-Agent": "Mozilla/5.0"}

BASE_URL = "https://godbrand69.github.io/mal-profile"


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


def fetch_image(url: str):
    if not url:
        return None
    clean_url = url.replace("/r/96x136/", "/").replace("/r/192x272/", "/")
    try:
        req = urllib.request.Request(clean_url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=15) as resp:
            return Image.open(io.BytesIO(resp.read())).convert("RGBA")
    except Exception:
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
    glass = [(cx - 8, cy - 10), (cx + 8, cy - 10), (cx + 6, cy + 10), (cx - 6, cy + 10)]
    liquid = [(cx - 6, cy - 1), (cx + 6, cy - 1), (cx + 5, cy + 8), (cx - 5, cy + 8)]
    draw.polygon(liquid, fill=HOTPINK)
    draw.polygon(glass, outline=SOFTPINK, width=2)
    draw.line([(cx - 5, cy + 7), (cx + 5, cy + 7)], fill=BLUSH, width=2)


def draw_demon_horns(draw: ImageDraw.ImageDraw, cx: int, top_y: int):
    left_horn = [
        (cx - 52, top_y + 22),
        (cx - 68, top_y + 8),
        (cx - 74, top_y - 2),
        (cx - 54, top_y + 8),
        (cx - 38, top_y + 20),
    ]
    right_horn = [
        (cx + 52, top_y + 22),
        (cx + 68, top_y + 8),
        (cx + 74, top_y - 2),
        (cx + 54, top_y + 8),
        (cx + 38, top_y + 20),
    ]
    draw.polygon(left_horn, fill=HOTPINK, outline=BLUSH)
    draw.polygon(right_horn, fill=HOTPINK, outline=BLUSH)


def make_main_title_banner(out_path: str):
    w, h = 540, 100
    glow_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow_layer)
    font = load_font(42, bold=True)

    text = "GODBRAND"
    bbox = gdraw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    tx, ty = (w - tw) // 2, 34

    draw_demon_horns(gdraw, w // 2, 12)
    gdraw.text((tx, ty), text, fill=HOTPINK, font=font)
    glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(radius=6))

    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    canvas.alpha_composite(glow_layer)
    draw = ImageDraw.Draw(canvas)

    draw_demon_horns(draw, w // 2, 12)
    draw.text((tx, ty), text, fill=WHITE, font=font)

    draw_shot_glass(draw, tx - 32, ty + 24)
    draw_shot_glass(draw, tx + tw + 32, ty + 24)
    draw_sparkle(draw, tx - 60, ty + 14, 7, BLUSH)
    draw_sparkle(draw, tx + tw + 60, ty + 14, 7, BLUSH)
    draw_sparkle(draw, w // 2, 14, 6, SOFTPINK)

    canvas.save(out_path, "PNG")


def make_section_header(title: str, out_path: str, icon: str = "shot"):
    w, h = 540, 48
    glow_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow_layer)
    font = load_font(20, bold=True)

    bbox = gdraw.textbbox((0, 0), title, font=font)
    tw = bbox[2] - bbox[0]
    tx, ty = (w - tw) // 2, 10

    gdraw.text((tx, ty), title, fill=HOTPINK, font=font)
    glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(radius=4))

    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    canvas.alpha_composite(glow_layer)
    draw = ImageDraw.Draw(canvas)

    draw.text((tx, ty), title, fill=WHITE, font=font)

    if icon == "shot":
        draw_shot_glass(draw, tx - 26, 22)
        draw_shot_glass(draw, tx + tw + 26, 22)
    else:
        draw_sparkle(draw, tx - 22, 22, 8, HOTPINK)
        draw_sparkle(draw, tx + tw + 22, 22, 8, HOTPINK)

    draw.line([(tx - 45, 42), (tx + tw + 45, 42)], fill=HOTPINK, width=2)
    canvas.save(out_path, "PNG")


def make_tile(img_url: str, out_path: str, w: int = 108, h: int = 162, pad_x: int = 5, pad_y: int = 4):
    poster_box = Image.new("RGBA", (w, h), CARD)
    poster = fetch_image(img_url)
    if poster:
        poster = ImageOps.fit(poster, (w, h), method=Image.Resampling.LANCZOS, centering=(0.5, 0.15))
        poster = poster.filter(ImageFilter.UnsharpMask(radius=1.0, percent=120, threshold=2))
        poster_box.paste(poster, (0, 0))

    poster_box = round_corners(poster_box, radius=9)
    draw = ImageDraw.Draw(poster_box)
    draw.rounded_rectangle([0, 0, w - 1, h - 1], radius=9, outline=HOTPINK, width=2)

    canvas = Image.new("RGBA", (w + pad_x * 2, h + pad_y * 2), (0, 0, 0, 0))
    canvas.paste(poster_box, (pad_x, pad_y), poster_box)
    canvas.save(out_path, "PNG")


def make_spacer(out_path: str, width: int = 54):
    Image.new("RGBA", (width, 1), (0, 0, 0, 0)).save(out_path, "PNG")


def make_3x3(items, out_path: str):
    cols, tile, gap, pad = 3, 148, 8, 14
    w = pad * 2 + cols * tile + (cols - 1) * gap
    h = pad * 2 + cols * tile + (cols - 1) * gap
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle([1, 1, w - 2, h - 2], radius=14, fill=CARD, outline=HOTPINK, width=2)

    for idx, item in enumerate(items[:9]):
        r, c = divmod(idx, cols)
        x, y = pad + c * (tile + gap), pad + r * (tile + gap)
        poster = fetch_image(item.get("image", ""))
        if poster:
            poster = ImageOps.fit(poster, (tile, tile), method=Image.Resampling.LANCZOS, centering=(0.5, 0.18))
            poster = poster.filter(ImageFilter.UnsharpMask(radius=1.0, percent=120, threshold=2))
            poster = round_corners(poster, radius=6)
            canvas.paste(poster, (x, y), poster)
        draw.rounded_rectangle([x, y, x + tile - 1, y + tile - 1], radius=6, outline=HOTPINK, width=1)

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


def build_staggered_bbcode(items, prefix: str, per_row: int = 5):
    spacer = f"[img]{BASE_URL}/assets/tiles/spacer.png[/img]"
    lines = []
    for row_idx, i in enumerate(range(0, len(items), per_row)):
        chunk = items[i : i + per_row]
        tiles = "".join(
            f"[url={a['url']}][img]{BASE_URL}/assets/tiles/{prefix}{i + j}.png[/img][/url]"
            for j, a in enumerate(chunk)
        )
        if len(items) > per_row:
            lines.append(f"{tiles}{spacer}" if row_idx % 2 == 0 else f"{spacer}{tiles}")
        else:
            lines.append(tiles)
    return "\n".join(lines)


def main():
    os.makedirs("assets/tiles", exist_ok=True)
    make_spacer("assets/tiles/spacer.png")

    with open("mal-data.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    watching = data.get("watching", [])[:10]
    completed = data.get("completed", [])[:10]
    favs = data.get("favorites3x3", [])

    make_main_title_banner("assets/header_title.png")
    make_section_header("WATCHING THIS SEASON", "assets/header_watching.png", icon="shot")
    make_section_header("LAST COMPLETED ANIME", "assets/header_completed.png", icon="sparkle")
    make_section_header("3×3 FAVORITES", "assets/header_3x3.png", icon="shot")

    for idx, a in enumerate(watching):
        make_tile(a.get("image", ""), f"assets/tiles/w{idx}.png")

    for idx, a in enumerate(completed):
        make_tile(a.get("image", ""), f"assets/tiles/c{idx}.png")

    make_3x3(favs, "assets/3x3.png")
    footer_url = convert_footer_webp()

    watching_bb = build_staggered_bbcode(watching, "w", per_row=5) or "[color=#ffd6eb]No seasonal anime right now.[/color]"
    completed_bb = build_staggered_bbcode(completed, "c", per_row=5) or "[color=#ffd6eb]No recently completed anime.[/color]"

    bbcode = f"""[center]
[img]{BASE_URL}/assets/heroimage.png[/img]

[img]{BASE_URL}/assets/header_title.png[/img]
[size=95][color=#ffd6eb][i]Late-night anime rot, questionable taste, and zero sleep.[/i][/color][/size]
[size=90][color=#ff66b2]✦ Pour a glass and judge my list ✦[/color][/size]

[img]{BASE_URL}/assets/header_watching.png[/img]
{watching_bb}

[img]{BASE_URL}/assets/header_completed.png[/img]
{completed_bb}

[img]{BASE_URL}/assets/header_3x3.png[/img]
[img]{BASE_URL}/assets/3x3.png[/img]

[color=#ff2a85]✦ ━━━━━━━━━━━━━━━ ✦[/color]

[img]{footer_url}[/img]

[size=80][color=#ff66b2]GODBRAND • auto-synced via GitHub Actions[/color][/size]
[/center]
"""

    with open("mal-bbcode.txt", "w", encoding="utf-8") as f:
        f.write(bbcode)
    print("Built crisp staggered tiles (no scores), spicy headers, 3x3.png, and mal-bbcode.txt")


if __name__ == "__main__":
    main()

import io
import json
import os
import urllib.request
from PIL import Image, ImageDraw, ImageFont, ImageOps

BG = (7, 5, 9)
CARD = (16, 10, 20)
HOTPINK = (255, 42, 133)
SOFTPINK = (255, 214, 235)
WHITE = (255, 255, 255)
HEADERS = {"User-Agent": "Mozilla/5.0"}

BASE_URL = "https://godbrand69.github.io/mal-profile"

def load_font(size: int, bold: bool = False):
    paths = (
        ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"]
        if bold
        else ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"]
    )
    for p in paths:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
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

def make_tile(img_url: str, badge: str, out_path: str, w: int = 120, h: int = 180):
    canvas = Image.new("RGB", (w, h), CARD)
    poster = fetch_image(img_url)
    if poster:
        poster = ImageOps.fit(poster, (w, h), method=Image.Resampling.LANCZOS, centering=(0.5, 0.15))
        canvas.paste(poster, (0, 0))

    draw = ImageDraw.Draw(canvas)
    draw.rectangle([0, 0, w - 1, h - 1], outline=HOTPINK, width=2)

    if badge:
        font = load_font(11, bold=True)
        bbox = draw.textbbox((0, 0), badge, font=font)
        bw, bh = bbox[2] - bbox[0] + 8, bbox[3] - bbox[1] + 4
        bx, by = w - bw - 4, 4
        draw.rounded_rectangle([bx, by, bx + bw, by + bh], radius=3, fill=BG, outline=HOTPINK, width=1)
        draw.text((bx + 4, by + 1), badge, fill=SOFTPINK, font=font)

    canvas.save(out_path, "PNG")

def make_3x3(items, out_path: str):
    cols, tile, gap, pad = 3, 170, 8, 16
    w = pad * 2 + cols * tile + (cols - 1) * gap
    h = pad * 2 + cols * tile + (cols - 1) * gap
    canvas = Image.new("RGB", (w, h), BG)
    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle([1, 1, w - 2, h - 2], radius=12, fill=CARD, outline=HOTPINK, width=2)

    for idx, item in enumerate(items[:9]):
        r, c = divmod(idx, cols)
        x, y = pad + c * (tile + gap), pad + r * (tile + gap)
        poster = fetch_image(item.get("image", ""))
        if poster:
            poster = ImageOps.fit(poster, (tile, tile), method=Image.Resampling.LANCZOS, centering=(0.5, 0.18))
            canvas.paste(poster, (x, y))
        draw.rectangle([x, y, x + tile - 1, y + tile - 1], outline=HOTPINK, width=1)

    canvas.save(out_path, "PNG")

def convert_footer_webp():
    src = "assets/footerimg.webp"
    dst = "assets/footerimg.gif"
    if not os.path.exists(src):
        return f"{BASE_URL}/assets/footerimg.webp"
    try:
        im = Image.open(src)
        frames = []
        durations = []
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

def build_bbcode_rows(items, prefix: str, per_row: int = 4):
    lines = []
    for i in range(0, len(items), per_row):
        chunk = items[i : i + per_row]
        row = " ".join(
            f"[url={a['url']}][img]{BASE_URL}/assets/tiles/{prefix}{i + j}.png[/img][/url]"
            for j, a in enumerate(chunk)
        )
        lines.append(row)
    return "\n".join(lines)

def main():
    os.makedirs("assets/tiles", exist_ok=True)
    with open("mal-data.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    watching = data.get("watching", [])
    completed = data.get("completed", [])[:12]
    favs = data.get("favorites3x3", [])

    for idx, a in enumerate(watching):
        badge = f"EP {a['watched']}" if a.get("watched") else "WATCH"
        make_tile(a.get("image", ""), badge, f"assets/tiles/w{idx}.png")

    for idx, a in enumerate(completed):
        badge = f"★ {a['score']}" if a.get("score") else "DONE"
        make_tile(a.get("image", ""), badge, f"assets/tiles/c{idx}.png")

    make_3x3(favs, "assets/3x3.png")
    footer_url = convert_footer_webp()

    watching_bb = build_bbcode_rows(watching, "w", per_row=4) or "[color=#ffd6eb]No seasonal anime right now.[/color]"
    completed_bb = build_bbcode_rows(completed, "c", per_row=4) or "[color=#ffd6eb]No recently completed anime.[/color]"

    bbcode = f"""[center]
[img]{BASE_URL}/assets/heroimage.png[/img]

[size=180][b][color=#ff2a85]✦ GODBRAND ✦[/color][/b][/size]
[size=95][color=#ff66b2]Late-night anime rot, questionable taste, and zero sleep. Pour a glass and judge my list.[/color][/size]

[color=#ff2a85]━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━[/color]

[size=120][b][color=#ff2a85]✦ WATCHING THIS SEASON ✦[/color][/b][/size]
{watching_bb}

[color=#ff2a85]━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━[/color]

[size=120][b][color=#ff2a85]✦ LAST COMPLETED ANIME ✦[/color][/b][/size]
{completed_bb}

[color=#ff2a85]━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━[/color]

[size=120][b][color=#ff2a85]✦ 3×3 FAVORITES ✦[/color][/b][/size]
[img]{BASE_URL}/assets/3x3.png[/img]

[color=#ff2a85]━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━[/color]

[img]{footer_url}[/img]
[/center]
"""

    with open("mal-bbcode.txt", "w", encoding="utf-8") as f:
        f.write(bbcode)
    print("Built tiles, 3x3.png, footerimg.gif, and mal-bbcode.txt")

if __name__ == "__main__":
    main()

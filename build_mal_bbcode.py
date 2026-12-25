import io
import json
import os
import re
import time
import urllib.request
from PIL import Image, ImageDraw, ImageFilter, ImageOps

CARD = (16, 10, 20, 255)
HOTPINK = (255, 42, 133, 255)
HEADERS = {"User-Agent": "Mozilla/5.0"}

BASE_URL = "https://godbrand69.github.io/mal-profile"


def fetch_hd_image(url: str):
    if not url:
        return None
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


def make_tile(
    img_url: str,
    out_path: str,
    w: int = 106,
    h: int = 159,
    pad_x: int = 7,
    pad_y: int = 7,
    radius: int = 10,
    focus_y: float = 0.15,
):
    tile = Image.new("RGBA", (w, h), CARD)
    poster = fetch_hd_image(img_url)
    if poster:
        poster = ImageOps.fit(poster, (w, h), method=Image.Resampling.LANCZOS, centering=(0.5, focus_y))
        poster = poster.filter(ImageFilter.UnsharpMask(radius=0.8, percent=115, threshold=2))
        tile.paste(poster, (0, 0))

    tile = round_corners(tile, radius=radius)
    draw = ImageDraw.Draw(tile)
    draw.rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, outline=HOTPINK, width=2)

    # Transparent outer padding creates clean gaps between every poster
    canvas = Image.new("RGBA", (w + pad_x * 2, h + pad_y * 2), (0, 0, 0, 0))
    canvas.paste(tile, (pad_x, pad_y), tile)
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


def build_clickable_rows(items, prefix: str, version: int, per_row: int = 5):
    lines = []
    for i in range(0, len(items), per_row):
        chunk = items[i : i + per_row]
        row = "".join(
            f"[url={a['url']}][img]{BASE_URL}/assets/tiles/{prefix}{i + j}.png?v={version}[/img][/url]"
            for j, a in enumerate(chunk)
        )
        lines.append(row)
    return "\n".join(lines)


def main():
    os.makedirs("assets/tiles", exist_ok=True)
    version = int(time.time())

    with open("mal-data.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    watching = data.get("watching", [])[:10]
    completed = data.get("completed", [])[:10]
    favs = data.get("favorites3x3", [])[:9]

    # Clean HD posters with spacing and zero tags/scores
    for idx, a in enumerate(watching):
        make_tile(a.get("image", ""), f"assets/tiles/w{idx}.png", w=106, h=159, pad_x=7, pad_y=7)

    for idx, a in enumerate(completed):
        make_tile(a.get("image", ""), f"assets/tiles/c{idx}.png", w=106, h=159, pad_x=7, pad_y=7)

    # Clean HD clickable 3x3 square tiles with spacing
    for idx, a in enumerate(favs):
        make_tile(a.get("image", ""), f"assets/tiles/f{idx}.png", w=154, h=154, pad_x=6, pad_y=6, radius=9, focus_y=0.18)

    footer_url = convert_footer_webp()

    watching_bb = build_clickable_rows(watching, "w", version, per_row=5) or "[color=#ffd6eb]No seasonal anime right now.[/color]"
    completed_bb = build_clickable_rows(completed, "c", version, per_row=5) or "[color=#ffd6eb]No recently completed anime.[/color]"
    favs_bb = build_clickable_rows(favs, "f", version, per_row=3)

        bbcode = f"""[center]
[img]{BASE_URL}/assets/heroimage.png[/img]


[size=110][color=#d9468f]✧  ⛧  ✦  [/color][color=#ff2a85]━━━━━━━━[/color][color=#d9468f]  ✦  ⛧  ✧[/color][/size]
[size=280][b][color=#ff2a85]G[/color][color=#e62e8a]O[/color][color=#cc3399]D[/color][color=#a855f7]B[/color][color=#a855f7]R[/color][color=#cc3399]A[/color][color=#e62e8a]N[/color][color=#ff2a85]D[/color][/b][/size]
[size=95][color=#c94b86][i]Late-night anime rot, questionable taste, and zero sleep.[/i][/color][/size]
[size=90][color=#ff2a85]✦ Pour a glass and judge my list ✦[/color][/size]



[size=130][b][color=#a855f7]✦[/color] [color=#ff2a85]WATCHING THIS SEASON[/color] [color=#a855f7]✦[/color][/b][/size]
[color=#ff2a85]━━━━━━━━━━━━━━━━━━━━━━━━━━━━[/color]

{watching_bb}



[size=130][b][color=#a855f7]✦[/color] [color=#ff2a85]LAST COMPLETED ANIME[/color] [color=#a855f7]✦[/color][/b][/size]
[color=#ff2a85]━━━━━━━━━━━━━━━━━━━━━━━━━━━━[/color]

{completed_bb}



[size=130][b][color=#a855f7]✦[/color] [color=#ff2a85]3×3 FAVORITES[/color] [color=#a855f7]✦[/color][/b][/size]
[color=#ff2a85]━━━━━━━━━━━━━━━━━━━━━━━━━━━━[/color]

{favs_bb}



[color=#ff2a85]✦ ━━━━━━━━━━━━━━━━━━ ✦[/color]

[img]{footer_url}[/img]

[size=85][color=#ff2a85]✧ ━━━  [/color][color=#a855f7]G O D B R A N D[/color][color=#ff2a85]  ━━━ ✧[/color][/size]
[/center]
"""


    with open("mal-bbcode.txt", "w", encoding="utf-8") as f:
        f.write(bbcode)
    print("Built clean spaced HD tiles, spiced GODBRAND header, and mal-bbcode.txt")


if __name__ == "__main__":
    main()

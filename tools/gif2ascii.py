import argparse
import json

from PIL import Image, ImageDraw, ImageSequence

PALETTE = [
    "#2c1820", "#8c4f46", "#9d5257", "#ae5468",
    "#bf5678", "#d05789", "#e2589a", "#d6bcc6",
    "#87606e", "#a8695d", "#b66f6f", "#c47481",
    "#d37a92", "#e17fa4", "#f084b6", "#f3e2e8",
]

RAMP = " .:-=+*#%@"


def hex_to_rgb(h):
    return tuple(int(h[i : i + 2], 16) for i in (1, 3, 5))


PALETTE_RGB = [hex_to_rgb(c) for c in PALETTE]
USABLE = range(1, len(PALETTE))

BG_MARK = (1, 2, 3)


def nearest(rgb):
    r1, g1, b1 = rgb
    best, best_d = 0, float("inf")
    for i in USABLE:
        r2, g2, b2 = PALETTE_RGB[i]
        rm = (r1 + r2) / 2
        dr, dg, db = r1 - r2, g1 - g2, b1 - b2
        d = (2 + rm / 256) * dr * dr + 4 * dg * dg + (2 + (255 - rm) / 256) * db * db
        if d < best_d:
            best, best_d = i, d
    return best


def background_mask(rgb, thresh):
    img = rgb.copy()
    w, h = img.size
    px = img.load()
    edges = [(x, y) for x in range(w) for y in (0, h - 1)] + [(x, y) for y in range(h) for x in (0, w - 1)]
    corner = px[0, 0]
    for x, y in edges:
        p = px[x, y]
        if p != BG_MARK and sum(abs(a - b) for a, b in zip(p, corner)) <= thresh * 3:
            ImageDraw.floodfill(img, (x, y), BG_MARK, thresh=thresh)
    mask = Image.new("L", (w, h), 0)
    mpx, ipx = mask.load(), img.load()
    for y in range(h):
        for x in range(w):
            if ipx[x, y] == BG_MARK:
                mpx[x, y] = 255
    return mask


def convert(src, cols, char_aspect, remove_bg, bg_thresh):
    image = Image.open(src)
    w, h = image.size
    rows = max(1, round(h / w * cols * char_aspect))

    frames, delays = [], []
    for frame in ImageSequence.Iterator(image):
        delays.append(frame.info.get("duration") or 100)
        rgb = frame.convert("RGB")
        small = rgb.resize((cols, rows), Image.Resampling.BOX)
        if remove_bg:
            bg = background_mask(rgb, bg_thresh).resize((cols, rows), Image.Resampling.BOX)
        else:
            bg = Image.new("L", (cols, rows), 0)

        chars, colors = [], []
        for (r, g, b), bg_amount in zip(flat(small), flat(bg)):
            if bg_amount > 128:
                chars.append(" ")
                colors.append("7")
                continue
            lum = (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255
            lum = lum**0.6
            chars.append(RAMP[1 + min(len(RAMP) - 2, int(lum * (len(RAMP) - 1)))])
            colors.append(format(nearest((r, g, b)), "x"))
        frames.append({"chars": "".join(chars), "colors": "".join(colors)})

    return {"cols": cols, "rows": rows, "palette": PALETTE, "delays": delays, "frames": frames}


def flat(image):
    return image.get_flattened_data() if hasattr(image, "get_flattened_data") else image.getdata()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("src")
    p.add_argument("out")
    p.add_argument("--cols", type=int, default=80, help="width in characters (default 80)")
    p.add_argument(
        "--char-aspect",
        type=float,
        default=0.5,
        help="character width / line height; lower = squashed vertically (default 0.5)",
    )
    p.add_argument("--keep-bg", action="store_true", help="don't remove the background")
    p.add_argument("--bg-thresh", type=int, default=40, help="how different from the edge colour still counts as background")
    args = p.parse_args()

    data = convert(args.src, args.cols, args.char_aspect, not args.keep_bg, args.bg_thresh)
    with open(args.out, "w") as f:
        json.dump(data, f, separators=(",", ":"))
    print(f"{len(data['frames'])} frames, {data['cols']}x{data['rows']} -> {args.out}")


if __name__ == "__main__":
    main()

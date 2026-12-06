#!/usr/bin/env python3
"""Generate unified Bangkok Field Notes manga-style animated GIFs for the 4 README project panels."""

from __future__ import annotations

import math
from pathlib import Path
from typing import Callable

from PIL import Image, ImageDraw, ImageFont


WIDTH = 720
HEIGHT = 300
SCALE = 2
SW = WIDTH * SCALE
SH = HEIGHT * SCALE
FRAMES = 32
DURATION_MS = 80

PALETTE = {
    "bg": "#151824",
    "panel": "#1A1F30",
    "border": "#292D40",
    "shadow": "#0D0F18",
    "grid": "#1F2436",
    "coral": "#FF754D",
    "coral_soft": "#FF946E",
    "gold": "#FFCE62",
    "gold_dark": "#C98A2C",
    "teal": "#9ACBCB",
    "teal_dark": "#264D52",
    "teal_mid": "#4B8B8B",
    "cream": "#FFF1CA",
    "white": "#FFF8E7",
    "navy": "#263F60",
}


def hex_rgba(hex_color: str, alpha: int = 255) -> tuple[int, int, int, int]:
    h = hex_color.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


def composite_layer(base: Image.Image, draw_fn: Callable[[ImageDraw.ImageDraw], None]) -> None:
    """Alpha-composite translucent shapes onto an opaque canvas cleanly."""
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(layer))
    base.alpha_composite(layer)


def load_font(size: int) -> ImageFont.ImageFont:
    for candidate in (
        "C:/Windows/Fonts/consolab.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
    ):
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size=size)
    return ImageFont.load_default(size=size)


def draw_panel_base(accent: str, tag: str, diagonal_accent: bool = True) -> Image.Image:
    """Create the shared Bangkok Field Notes manga panel frame at 2x resolution."""
    img = Image.new("RGBA", (SW, SH), hex_rgba(PALETTE["bg"]))
    draw = ImageDraw.Draw(img)

    # Subtle map grid.
    step = 48
    for x in range(0, SW, step):
        draw.line((x, 0, x, SH), fill=hex_rgba(PALETTE["grid"]), width=2)
    for y in range(0, SH, step):
        draw.line((0, y, SW, y), fill=hex_rgba(PALETTE["grid"]), width=2)

    # Diagonal manga split panel on the right.
    if diagonal_accent:
        draw.polygon(
            [(SW - 420, 0), (SW, 0), (SW, SH), (SW - 520, SH)],
            fill=hex_rgba(PALETTE["panel"]),
        )
        draw.line((SW - 420, 0, SW - 520, SH), fill=hex_rgba(PALETTE["border"]), width=6)

    # Comic halftone corner dots (top-right & bottom-left).
    for gy in range(22, 168, 18):
        for gx in range(SW - 240 + (gy // 2), SW - 20, 18):
            draw.ellipse((gx - 3, gy - 3, gx + 3, gy + 3), fill=hex_rgba(PALETTE["border"]))
    for gy in range(SH - 148, SH - 20, 18):
        for gx in range(20, 220 - ((SH - gy) // 2), 18):
            draw.ellipse((gx - 3, gy - 3, gx + 3, gy + 3), fill=hex_rgba(PALETTE["border"]))

    # Manga speed lines in corners (composited cleanly so interior stays alpha=255).
    def _speed_lines(ld: ImageDraw.ImageDraw) -> None:
        ld.polygon([(0, 88), (210, 128), (0, 112)], fill=hex_rgba(PALETTE["shadow"], 190))
        ld.polygon([(SW, SH - 32), (SW - 210, SH - 84), (SW, SH - 56)], fill=hex_rgba(PALETTE["shadow"], 190))

    composite_layer(img, _speed_lines)

    # Top accent bar + issue badge pill.
    draw.rectangle((0, 0, SW, 12), fill=hex_rgba(accent))
    font = load_font(22)
    pill_w = len(tag) * 15 + 36
    draw.rounded_rectangle((28, 28, 28 + pill_w, 72), radius=10, fill=hex_rgba(PALETTE["bg"]), outline=hex_rgba(accent), width=3)
    draw.text((46, 38), tag, font=font, fill=hex_rgba(accent))

    # Crisp inner panel border + bottom-right corner crosshair.
    draw.rounded_rectangle((3, 3, SW - 4, SH - 4), radius=24, outline=hex_rgba(accent), width=5)
    draw.line((SW - 38, SH - 24, SW - 18, SH - 24), fill=hex_rgba(PALETTE["cream"]), width=3)
    draw.line((SW - 28, SH - 34, SW - 28, SH - 14), fill=hex_rgba(PALETTE["cream"]), width=3)
    return img


def finish_frame(img_2x: Image.Image) -> Image.Image:
    """Downscale 2x canvas and apply rounded mask onto transparent outer corners."""
    small = img_2x.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS)
    mask = Image.new("L", (WIDTH, HEIGHT), 0)
    mdraw = ImageDraw.Draw(mask)
    mdraw.rounded_rectangle((0, 0, WIDTH - 1, HEIGHT - 1), radius=12, fill=255)
    canvas = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    canvas.paste(small, (0, 0), mask)
    return canvas


def render_atlas(t: float) -> Image.Image:
    """01 // GIS — Bangkok district polygon map, Chao Phraya river, pulsing coral beacon."""
    img = draw_panel_base(PALETTE["teal"], "01 // GIS")
    draw = ImageDraw.Draw(img)

    # District polygons in warm Bangkok palette.
    districts = [
        ([(520, 44), (710, 88), (745, 224), (540, 260), (455, 165)], PALETTE["gold"]),
        ([(714, 92), (950, 64), (1055, 198), (750, 224)], PALETTE["coral_soft"]),
        ([(544, 266), (746, 230), (900, 345), (785, 515), (528, 455)], PALETTE["teal"]),
        ([(754, 230), (1048, 204), (1120, 385), (906, 344)], PALETTE["cream"]),
    ]
    for poly, fill_hex in districts:
        draw.polygon(poly, fill=hex_rgba(fill_hex), outline=hex_rgba(PALETTE["bg"]), width=8)

    # Secondary telemetry link inside the map.
    draw.line((590, 152, 746, 224), fill=hex_rgba(PALETTE["bg"]), width=5)
    draw.line((746, 224, 916, 310), fill=hex_rgba(PALETTE["bg"]), width=5)
    draw.ellipse((578, 140, 602, 164), fill=hex_rgba(PALETTE["cream"]), outline=hex_rgba(PALETTE["bg"]), width=5)
    draw.ellipse((904, 298, 928, 322), fill=hex_rgba(PALETTE["gold"]), outline=hex_rgba(PALETTE["bg"]), width=5)

    # Chao Phraya winding river.
    river_pts = [
        (430, -20), (505, 95), (470, 200), (410, 305),
        (460, 415), (525, 520), (495, 630),
    ]
    draw.line(river_pts, fill=hex_rgba(PALETTE["bg"]), width=52, joint="curve")
    draw.line(river_pts, fill=hex_rgba(PALETTE["navy"]), width=38, joint="curve")
    draw.line(river_pts, fill=hex_rgba(PALETTE["teal"]), width=14, joint="curve")

    # Animated radar pulse + coral pin at district junction.
    cx, cy = 746, 224
    pulse = 0.5 - 0.5 * math.cos(t * 2 * math.pi)
    ring_r = round(34 + pulse * 46)
    ring_alpha = round(230 * (1.0 - pulse * 0.75))
    composite_layer(
        img,
        lambda ld: ld.ellipse(
            (cx - ring_r, cy - ring_r, cx + ring_r, cy + ring_r),
            outline=hex_rgba(PALETTE["coral"], ring_alpha),
            width=6,
        ),
    )
    draw.ellipse((cx - 26, cy - 26, cx + 26, cy + 26), fill=hex_rgba(PALETTE["coral"]), outline=hex_rgba(PALETTE["bg"]), width=8)
    draw.ellipse((cx - 8, cy - 8, cx + 8, cy + 8), fill=hex_rgba(PALETTE["cream"]))
    return finish_frame(img)


def render_traffic(t: float) -> Image.Image:
    """02 // TRANSIT — Diagonal Bangkok avenue, moving light trails, cycling signal."""
    img = draw_panel_base(PALETTE["coral"], "02 // TRANSIT")
    draw = ImageDraw.Draw(img)

    # Diagonal roadway across the panel.
    road_poly = [(-40, 390), (SW + 40, 80), (SW + 40, 240), (-40, 550)]
    draw.polygon(road_poly, fill=hex_rgba(PALETTE["panel"]), outline=hex_rgba(PALETTE["border"]), width=8)

    # Dashed center lane markings.
    dx, dy = SW + 80, -310
    length = math.hypot(dx, dy)
    ux, uy = dx / length, dy / length
    for s in range(0, int(length), 76):
        x1, y1 = -40 + ux * s, 470 + uy * s
        x2, y2 = -40 + ux * (s + 42), 470 + uy * (s + 42)
        draw.line((x1, y1, x2, y2), fill=hex_rgba(PALETTE["cream"]), width=6)

    # Moving vehicle blocks along the avenue (wrap cleanly across 1 cycle).
    def draw_vehicle(progress: float, lane_offset: float, body_len: float, color: str, glow: str, reverse: bool = False) -> None:
        dist = ((progress % 1.0) * (length + 280)) - 140
        nx, ny = -uy, ux
        cx = -40 + ux * dist + nx * lane_offset
        cy = 470 + uy * dist + ny * lane_offset
        hl, hw = body_len / 2, 18
        pts = [
            (cx - ux * hl - nx * hw, cy - uy * hl - ny * hw),
            (cx + ux * hl - nx * hw, cy + uy * hl - ny * hw),
            (cx + ux * hl + nx * hw, cy + uy * hl + ny * hw),
            (cx - ux * hl + nx * hw, cy - uy * hl + ny * hw),
        ]
        draw.polygon(pts, fill=hex_rgba(color), outline=hex_rgba(PALETTE["bg"]), width=6)
        sign = -1 if reverse else 1
        gx, gy = cx + sign * ux * (hl - 8), cy + sign * uy * (hl - 8)
        draw.ellipse((gx - 10, gy - 10, gx + 10, gy + 10), fill=hex_rgba(glow))

    draw_vehicle(t + 0.15, -36, 130, PALETTE["teal"], PALETTE["cream"])
    draw_vehicle(t + 0.65, -36, 95, PALETTE["gold"], PALETTE["cream"])
    draw_vehicle(1.0 - t + 0.3, 36, 110, PALETTE["coral_soft"], PALETTE["gold"], reverse=True)

    # Traffic signal mast on the right.
    sx, sy = 1100, 72
    draw.rectangle((sx + 38, sy + 200, sx + 54, SH), fill=hex_rgba(PALETTE["border"]))
    draw.rounded_rectangle((sx, sy, sx + 92, sy + 230), radius=28, fill=hex_rgba(PALETTE["bg"]), outline=hex_rgba(PALETTE["cream"]), width=5)
    phase = int(t * 3) % 3
    lights = [
        (sy + 48, PALETTE["coral"], phase == 0),
        (sy + 115, PALETTE["gold"], phase == 1),
        (sy + 182, PALETTE["teal"], phase == 2),
    ]
    for ly, lcol, active in lights:
        fill = hex_rgba(lcol) if active else hex_rgba(PALETTE["border"])
        draw.ellipse((sx + 22, ly - 24, sx + 70, ly + 24), fill=fill, outline=hex_rgba(PALETTE["panel"]), width=4)
    return finish_frame(img)


def render_breath(t: float) -> Image.Image:
    """03 // CALM — Breathing rhythm rings and floating cream cloud companion."""
    img = draw_panel_base(PALETTE["teal"], "03 // CALM")
    draw = ImageDraw.Draw(img)

    cx, cy = SW // 2 + 20, SH // 2 + 12
    breath = 0.5 - 0.5 * math.cos(t * 2 * math.pi)

    # Expanding calm ellipses cleanly framing the floating character.
    for scale_mul, col, width in ((1.08, PALETTE["teal_dark"], 8), (0.90, PALETTE["teal"], 6), (0.72, PALETTE["gold"], 5)):
        rx = round((235 + breath * 75) * scale_mul)
        ry = round((134 + breath * 42) * scale_mul)
        draw.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), outline=hex_rgba(col), width=width)

    # Gentle floating calm sparkles around the halo.
    spark_specs = [
        (cx - 290, cy - 110, PALETTE["gold"], 0.0),
        (cx + 305, cy - 95, PALETTE["teal"], 0.33),
        (cx + 280, cy + 125, PALETTE["gold"], 0.66),
    ]
    for sx, sy, scol, poff in spark_specs:
        bob = round(math.sin((t + poff) * 2 * math.pi) * 10)
        r = 8 + round(4 * (0.5 + 0.5 * math.cos((t + poff) * 2 * math.pi)))
        draw.polygon([(sx, sy + bob - r), (sx + r // 2, sy + bob), (sx, sy + bob + r), (sx - r // 2, sy + bob)], fill=hex_rgba(scol))

    # Soft floating Exmello character in cream & coral blush.
    float_y = round(math.sin(t * 2 * math.pi) * 12)
    bx, by = cx, cy + float_y
    draw.rounded_rectangle((bx - 126, by - 72, bx + 126, by + 68), radius=68, fill=hex_rgba(PALETTE["cream"]), outline=hex_rgba(PALETTE["bg"]), width=9)
    # Peaceful closed eyes & coral cheek marks.
    draw.arc((bx - 60, by - 16, bx - 20, by + 16), start=15, end=165, fill=hex_rgba(PALETTE["bg"]), width=7)
    draw.arc((bx + 20, by - 16, bx + 60, by + 16), start=15, end=165, fill=hex_rgba(PALETTE["bg"]), width=7)
    draw.ellipse((bx - 82, by + 8, bx - 58, by + 24), fill=hex_rgba(PALETTE["coral_soft"]))
    draw.ellipse((bx + 58, by + 8, bx + 82, by + 24), fill=hex_rgba(PALETTE["coral_soft"]))
    return finish_frame(img)


def render_ledger(t: float) -> Image.Image:
    """04 // LEDGER — Tilted Thai expense receipt with animated Bangkok-palette bar chart."""
    img = draw_panel_base(PALETTE["gold"], "04 // LEDGER")

    # Draw upright receipt on an overlay, then rotate gently for crisp diagonal placement.
    overlay = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    rx1, ry1, rx2, ry2 = 580, 44, 960, 560
    # Offset hard comic shadow behind receipt.
    od.rectangle((rx1 + 16, ry1 + 16, rx2 + 16, ry2 + 16), fill=hex_rgba(PALETTE["shadow"]))
    # Zigzag bottom receipt edge.
    zig_pts = [(rx1, ry1), (rx2, ry1), (rx2, ry2)]
    step = 38
    for zx in range(rx2, rx1, -step):
        zig_pts.append((zx - step // 2, ry2 - 22))
        zig_pts.append((zx - step, ry2))
    od.polygon(zig_pts, fill=hex_rgba(PALETTE["cream"]), outline=hex_rgba(PALETTE["bg"]), width=8)

    # Coral header band + ledger text lines.
    od.rectangle((rx1 + 36, ry1 + 36, rx2 - 36, ry1 + 66), fill=hex_rgba(PALETTE["coral"]))
    for line_y, lw in ((ry1 + 104, 240), (ry1 + 138, 175), (ry1 + 172, 215)):
        od.rectangle((rx1 + 42, line_y, rx1 + 42 + lw, line_y + 12), fill=hex_rgba(PALETTE["bg"]))
    od.line((rx1 + 42, ry1 + 216, rx2 - 42, ry1 + 216), fill=hex_rgba(PALETTE["border"]), width=4)

    # Animated spending bars inside the receipt.
    bar_specs = [
        (rx1 + 56, 78, PALETTE["teal_mid"], 0.0),
        (rx1 + 126, 134, PALETTE["coral"], 0.25),
        (rx1 + 196, 162, PALETTE["gold_dark"], 0.5),
        (rx1 + 266, 118, PALETTE["navy"], 0.75),
    ]
    base_y = ry2 - 78
    for bx, max_h, bcol, phase_off in bar_specs:
        wave = 0.62 + 0.38 * math.sin((t + phase_off) * 2 * math.pi)
        bh = round(max_h * wave)
        od.rounded_rectangle((bx, base_y - bh, bx + 42, base_y), radius=6, fill=hex_rgba(bcol), outline=hex_rgba(PALETTE["bg"]), width=4)

    rotated = overlay.rotate(-8, resample=Image.Resampling.BICUBIC, center=(770, 300))
    img.alpha_composite(rotated)

    # Floating gold coin accent beside the receipt.
    draw = ImageDraw.Draw(img)
    coin_y = 148 + round(math.sin(t * 2 * math.pi) * 10)
    draw.ellipse((980, coin_y, 1060, coin_y + 80), fill=hex_rgba(PALETTE["gold"]), outline=hex_rgba(PALETTE["bg"]), width=8)
    draw.ellipse((996, coin_y + 16, 1044, coin_y + 64), outline=hex_rgba(PALETTE["gold_dark"]), width=4)
    coin_font = load_font(34)
    draw.text((1009, coin_y + 22), "B", font=coin_font, fill=hex_rgba(PALETTE["bg"]))
    return finish_frame(img)


def save_gif(frames: list[Image.Image], output_path: Path) -> int:
    """Quantize frames with shared palette, transparent corners, and delta disposal."""
    strip = Image.new("RGB", (WIDTH * len(frames), HEIGHT))
    for i, fr in enumerate(frames):
        rgb = Image.new("RGB", (WIDTH, HEIGHT), hex_rgba(PALETTE["bg"])[:3])
        rgb.paste(fr, (0, 0), fr)
        strip.paste(rgb, (i * WIDTH, 0))
    quant_palette = strip.quantize(colors=127, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)

    # Reserve palette index 127 for transparent rounded corners.
    raw_pal = quant_palette.getpalette()[: 127 * 3] + [0, 0, 0] + [0, 0, 0] * (256 - 128)
    pal_img = Image.new("P", (1, 1))
    pal_img.putpalette(raw_pal)

    p_frames: list[Image.Image] = []
    for fr in frames:
        rgb = Image.new("RGB", (WIDTH, HEIGHT), hex_rgba(PALETTE["bg"])[:3])
        rgb.paste(fr, (0, 0), fr)
        q = rgb.quantize(palette=pal_img, dither=Image.Dither.NONE)
        alpha = fr.getchannel("A")
        q_bytes = bytearray(q.tobytes())
        a_bytes = alpha.tobytes()
        for idx, a in enumerate(a_bytes):
            if a < 128:
                q_bytes[idx] = 127
        out_p = Image.frombytes("P", (WIDTH, HEIGHT), bytes(q_bytes))
        out_p.putpalette(raw_pal)
        p_frames.append(out_p)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    # disposal=1 keeps the rounded panel opaque pixels in place so Pillow delta-compresses only moving regions.
    p_frames[0].save(
        output_path,
        save_all=True,
        append_images=p_frames[1:],
        duration=DURATION_MS,
        loop=0,
        transparency=127,
        disposal=1,
        optimize=True,
    )
    return output_path.stat().st_size


def main() -> int:
    builders: list[tuple[str, Callable[[float], Image.Image]]] = [
        ("atlas.gif", render_atlas),
        ("traffic.gif", render_traffic),
        ("breath.gif", render_breath),
        ("ledger.gif", render_ledger),
    ]
    for filename, fn in builders:
        frames = [fn(i / FRAMES) for i in range(FRAMES)]
        size = save_gif(frames, Path("assets") / filename)
        print(f"Generated assets/{filename}: {size} bytes ({WIDTH}x{HEIGHT}, {FRAMES} frames)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

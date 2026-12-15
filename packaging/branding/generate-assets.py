#!/usr/bin/env python3
"""Generate clean Plymouth and desktop PNG branding assets from OWL-LOGO.svg.

Uses only PyGObject (GdkPixbuf) + Python stdlib (zero external PyPI dependencies).
Renders OWL-LOGO.svg inside an anti-aliased circular emblem badge so the shield's
original white/charcoal/copper-orange artwork stays 100% intact on dark Plymouth
boot screens and light/dark GNOME & Subiquity surfaces.
"""

from __future__ import annotations

import math
from pathlib import Path
import sys

import gi

gi.require_version("GdkPixbuf", "2.0")
from gi.repository import GdkPixbuf, GLib


def render_badged_logo_png(svg_path: Path, out_png: Path, size: int) -> None:
    inner = int(round(size * 0.78))
    offset = (size - inner) // 2

    logo_pb = GdkPixbuf.Pixbuf.new_from_file_at_scale(str(svg_path), inner, inner, True)
    if not logo_pb.get_has_alpha():
        logo_pb = logo_pb.add_alpha(False, 0, 0, 0)

    canvas = GdkPixbuf.Pixbuf.new(GdkPixbuf.Colorspace.RGB, True, 8, size, size)
    canvas.fill(0xFFFFFFFF)
    logo_pb.composite(
        canvas,
        offset,
        offset,
        logo_pb.get_width(),
        logo_pb.get_height(),
        offset,
        offset,
        1.0,
        1.0,
        GdkPixbuf.InterpType.BILINEAR,
        255,
    )

    # Apply smooth anti-aliased circular mask with subtle copper-orange (#D47131) rim
    width = canvas.get_width()
    height = canvas.get_height()
    rowstride = canvas.get_rowstride()
    n_channels = canvas.get_n_channels()
    buf = bytearray(canvas.get_pixels())

    cx = (width - 1) / 2.0
    cy = (height - 1) / 2.0
    outer_r = min(width, height) / 2.0 - 1.5
    ring_inner_r = outer_r - max(2.0, size * 0.018)

    for y in range(height):
        dy = y - cy
        row_off = y * rowstride
        for x in range(width):
            dx = x - cx
            dist = math.hypot(dx, dy)
            i = row_off + x * n_channels
            if dist > outer_r + 1.0:
                buf[i + 3] = 0
            elif dist >= ring_inner_r:
                # Subtle copper-orange accent ring (#D47131 = 212, 113, 49)
                alpha = max(0.0, min(1.0, (outer_r + 1.0 - dist) / 1.5))
                blend = max(0.0, min(1.0, (dist - ring_inner_r) / 1.2))
                buf[i] = int(buf[i] * (1 - blend) + 212 * blend)
                buf[i + 1] = int(buf[i + 1] * (1 - blend) + 113 * blend)
                buf[i + 2] = int(buf[i + 2] * (1 - blend) + 49 * blend)
                buf[i + 3] = int(round(alpha * 255))

    out_png.parent.mkdir(parents=True, exist_ok=True)
    final_pb = GdkPixbuf.Pixbuf.new_from_bytes(
        GLib.Bytes.new(bytes(buf)),
        GdkPixbuf.Colorspace.RGB,
        True,
        8,
        width,
        height,
        rowstride,
    )
    final_pb.savev(str(out_png), "png", [], [])


def make_solid_png(out_png: Path, width: int, height: int, rgba: tuple[int, int, int, int], radius: float = 0.0) -> None:
    """Create rounded-rect / solid UI sprites for Plymouth progress bar & password prompt."""
    buf = bytearray(width * height * 4)
    r_c, g_c, b_c, a_c = rgba
    for y in range(height):
        for x in range(width):
            alpha = a_c
            if radius > 0.0:
                dx = max(radius - x, 0.0, x - (width - 1 - radius))
                dy = max(radius - y, 0.0, y - (height - 1 - radius))
                dist = math.hypot(dx, dy)
                if dist > radius + 0.5:
                    alpha = 0
                elif dist > radius - 0.5:
                    alpha = int(a_c * max(0.0, min(1.0, radius + 0.5 - dist)))
            i = (y * width + x) * 4
            buf[i] = r_c
            buf[i + 1] = g_c
            buf[i + 2] = b_c
            buf[i + 3] = alpha
    out_png.parent.mkdir(parents=True, exist_ok=True)
    pb = GdkPixbuf.Pixbuf.new_from_bytes(
        GLib.Bytes.new(bytes(buf)),
        GdkPixbuf.Colorspace.RGB,
        True,
        8,
        width,
        height,
        width * 4,
    )
    pb.savev(str(out_png), "png", [], [])


def generate_all(svg_path: Path, out_dir: Path) -> list[Path]:
    created: list[Path] = []
    for name, size in (
        ("owl-logo-256.png", 256),
        ("owl-logo-192.png", 192),
        ("owl-logo-128.png", 128),
        ("owl-logo-64.png", 64),
    ):
        p = out_dir / name
        render_badged_logo_png(svg_path, p, size)
        created.append(p)

    # Plymouth UI sprites (harmonized with #121216 bg & #D47131 OWL accent)
    sprites = [
        ("progress_box.png", 280, 8, (48, 48, 56, 255), 4.0),
        ("progress_bar.png", 280, 8, (212, 113, 49, 255), 4.0),
        ("entry.png", 320, 38, (32, 32, 38, 255), 8.0),
        ("bullet.png", 10, 10, (212, 113, 49, 255), 5.0),
    ]
    for name, w, h, rgba, rad in sprites:
        p = out_dir / name
        make_solid_png(p, w, h, rgba, radius=rad)
        created.append(p)

    return created


def main() -> None:
    root = Path(__file__).resolve().parents[2]
    svg = Path(sys.argv[1]) if len(sys.argv) > 1 else root / "OWL-LOGO.svg"
    out_dir = Path(sys.argv[2]) if len(sys.argv) > 2 else root / "packaging" / "branding" / "generated"
    for f in generate_all(svg, out_dir):
        print(f"[OWLOS Branding] Generated {f}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Doom Source Code Poster Generator
Produces a 24" x 36" poster at 150 DPI with syntax-highlighted C code
spiraling around a centered cover art image.

Usage:
    pip install Pillow pygments
    python doom_poster.py --code doom_source.c --image doom_cover.jpg --output poster.png

Arguments:
    --code    Path to the doom source file (all on one line is fine)
    --image   Path to the cover art image
    --output  Output filename (PNG recommended; use .jpg for smaller file)
    --dpi     DPI for output (default: 150 — good balance of quality/file size)
              Use 300 for print-ready quality (very large file)
"""

import argparse
import math
from PIL import Image, ImageDraw, ImageFont
from pygments import lex
from pygments.lexers import CLexer
from pygments.styles import get_style_by_name
from pygments.token import Token


# ── Configuration ────────────────────────────────────────────────────────────

POSTER_W_IN = 27
POSTER_H_IN = 40
BACKGROUND  = (10, 10, 10)       # near-black background
STYLE_NAME  = "monokai"          # pygments style: monokai, dracula, vim, etc.
FONT_SIZE   = 4                 # points — decrease if code doesn't fit
COVER_FRAC  = 0.30               # cover art occupies this fraction of poster height
LINE_SPACING = 0.85             # multiplier on font size

# Fallback monospace fonts (tried in order)
FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
    "/usr/share/fonts/truetype/ubuntu/UbuntuMono-R.ttf",
    "/System/Library/Fonts/Menlo.ttc",
    "cour.ttf",  # Windows Courier
]


# ── Helpers ──────────────────────────────────────────────────────────────────

def load_font(size_px):
    for path in FONT_CANDIDATES:
        try:
            return ImageFont.truetype(path, size_px)
        except (IOError, OSError):
            continue
    print("Warning: no TrueType font found, falling back to default bitmap font.")
    return ImageFont.load_default()


def hex_to_rgb(h):
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))


def build_token_colors(style):
    """Return a dict mapping Pygments token types → RGB tuples."""
    colors = {}
    for token, s in style:
        if s.get("color"):
            colors[token] = hex_to_rgb(s["color"])
    return colors


def resolve_color(token, colors, default=(200, 200, 200)):
    """Walk up the token hierarchy to find the nearest defined color."""
    t = token
    while t:
        if t in colors:
            return colors[t]
        t = t.parent if hasattr(t, "parent") else None
    return default


def tokenize_code(code):
    """Return list of (token_type, text) pairs from C source."""
    lexer = CLexer(stripnl=False)
    return list(lex(code, lexer))


# ── Core rendering ───────────────────────────────────────────────────────────

def render_poster(code_path, image_path, output_path, dpi):
    W = POSTER_W_IN * dpi
    H = POSTER_H_IN * dpi
    font_px = max(4, int(FONT_SIZE * dpi / 72))
    line_h  = int(font_px * LINE_SPACING)

    print(f"Canvas: {W}x{H}px  |  font: {font_px}px  |  line height: {line_h}px")

    # -- Load assets --
    print("Loading code...")
    with open(code_path, "r", encoding="utf-8", errors="replace") as f:
        raw = f.read().replace("\t", "    ")
    # Reflow: split on whitespace into words, rebuild lines that fit poster width
    # (handles the "all on one line" case)

    print("Loading cover image...")
    cover_src = Image.open(image_path).convert("RGBA")

    print("Loading font...")
    font = load_font(font_px)

    # -- Poster canvas --
    poster = Image.new("RGB", (W, H), BACKGROUND)
    draw   = ImageDraw.Draw(poster)

    # -- Cover art placement (centered) --
    cover_h = int(H * COVER_FRAC)
    cover_w = int(cover_src.width * cover_h / cover_src.height)
    cover   = cover_src.resize((cover_w, cover_h), Image.LANCZOS).convert("RGB")
    cx = (W - cover_w) // 2
    cy = (H - cover_h) // 2
    # We'll paste the cover AFTER drawing text so it sits on top

    # -- Pygments style --
    style      = get_style_by_name(STYLE_NAME)
    token_clrs = build_token_colors(style)
    tokens     = tokenize_code(raw)

    # -- Build a flat list of (char, color) --
    print("Tokenizing...")
    char_colors = []
    for ttype, ttext in tokens:
        color = resolve_color(ttype, token_clrs)
        for ch in ttext:
            char_colors.append((ch, color))

    # -- Determine char width (monospace assumption) --
    bbox = font.getbbox("M")
    char_w = bbox[2] - bbox[0]

    # -- Define text regions (avoid the cover art rectangle) --
    # We'll render line by line, left to right, skipping columns that overlap cover.
    pad       = int(dpi * 0.15)   # ~0.15" margin
    cover_x0  = cx - int(dpi * 0.05)
    cover_x1  = cx + cover_w + int(dpi * 0.05)
    cover_y0  = cy - int(dpi * 0.05)
    cover_y1  = cy + cover_h + int(dpi * 0.05)

    cols_total = (W - 2 * pad) // char_w
    rows_total = (H - 2 * pad) // line_h

    print(f"Grid: {cols_total} cols x {rows_total} rows = {cols_total * rows_total:,} cells")
    print(f"Code chars available: {len(char_colors):,}")

    # Build list of (x, y) pixel positions for each cell, skipping cover area
    print("Building cell map...")
    cells = []
    for row in range(rows_total):
        y = pad + row * line_h
        for col in range(cols_total):
            x = pad + col * char_w
            # Skip if this cell overlaps the cover art box
            if (x + char_w > cover_x0 and x < cover_x1 and
                    y + line_h > cover_y0 and y < cover_y1):
                continue
            cells.append((x, y))

    print(f"Usable cells: {len(cells):,}")

    # Tile the code to fill all cells
    total_cells = len(cells)
    if len(char_colors) == 0:
        print("ERROR: No code characters found!")
        return

    # Tile/cycle the char list to fill every cell
    tiled = []
    while len(tiled) < total_cells:
        tiled.extend(char_colors)
    tiled = tiled[:total_cells]

    # -- Draw characters --
    print("Rendering text (this may take a while)...")
    # Batch by color for speed
    # Group consecutive same-color chars into runs per row for faster draws
    # Actually, draw_text calls are expensive; let's group by row and build strings

    # Rebuild into rows with color spans
    cell_idx = 0
    BATCH = 50000
    for i, (x, y) in enumerate(tiled):
        ch, color = tiled[i]
        if ch in ("\n", "\r"):
            ch = " "
        draw.text((cells[i][0], cells[i][1]), ch, font=font, fill=color)
        if i % BATCH == 0:
            print(f"  {i:,} / {total_cells:,} chars drawn ({100*i//total_cells}%)")

    # -- Paste cover art on top --
    print("Compositing cover art...")
    poster.paste(cover, (cx, cy))

    # Optional: subtle vignette/glow border around cover
    # (adds a dramatic effect — comment out if unwanted)
    glow_draw = ImageDraw.Draw(poster)
    for offset, alpha in [(6, 80), (3, 120), (1, 180)]:
        glow_draw.rectangle(
            [cx - offset, cy - offset, cx + cover_w + offset, cy + cover_h + offset],
            outline=(255, 50, 50, alpha), width=offset
        )

    # -- Save --
    print(f"Saving to {output_path}...")
    if output_path.lower().endswith(".jpg") or output_path.lower().endswith(".jpeg"):
        poster.save(output_path, "JPEG", quality=92)
    else:
        poster.save(output_path, "PNG")

    print(f"Done! Poster saved: {output_path}")
    w_in = poster.width / dpi
    h_in = poster.height / dpi
    print(f"  Size: {poster.width}x{poster.height}px ({w_in:.1f}\" x {h_in:.1f}\" @ {dpi} DPI)")


# ── Entry point ───────────────────────────────────────────────────────────────

def main():
    global STYLE_NAME
    parser = argparse.ArgumentParser(description="Generate a Doom source code poster.")
    parser.add_argument("--code",   required=True, help="Path to doom source file")
    parser.add_argument("--image",  required=True, help="Path to cover art image")
    parser.add_argument("--output", default="doom_poster.png", help="Output file path")
    parser.add_argument("--dpi",    type=int, default=150, help="DPI (150=preview, 300=print)")
    parser.add_argument("--style",  default=STYLE_NAME,
                        help=f"Pygments color style (default: {STYLE_NAME})")
    args = parser.parse_args()

    STYLE_NAME = args.style

    render_poster(args.code, args.image, args.output, args.dpi)


if __name__ == "__main__":
    main()
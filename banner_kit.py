#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LinkedIn Banner Kit — NodoSapien
================================
Plantillas de banner 1584x396 generadas con Python + Pillow.
Sin IA generativa: geometría y tipografía deterministas.

Uso:
    python banner_kit.py                          # todas las plantillas
    python banner_kit.py --template orbita        # solo una
    python banner_kit.py --name "Tu Nombre" --role "Tu rol" \
        --tagline "TU TAGLINE" --handle "github.com/tu-usuario"

El texto se centra en TEXT_CX (600 px) para dejar libre la esquina
inferior izquierda, donde LinkedIn superpone el avatar.
"""

import argparse
import math
import os
from dataclasses import dataclass
from functools import lru_cache

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))

# ----------------------------- CONFIG ---------------------------------
W, H = 1584, 396
S = 3
CW, CH = W * S, H * S

BG = (8, 9, 12)
INK = (242, 245, 249)
MUTED = (152, 162, 179)
DIM = (110, 118, 132)

TEXT_CX = 600            # centro del bloque de texto (antes 340 a la izquierda)
NAME_PX = 74
ROLE_PX = 23
MICRO_PX = 13

PALETTE = {
    "blue": (76, 141, 255),
    "cyan": (34, 211, 238),
    "violet": (167, 139, 250),
    "amber": (240, 164, 75),
    "green": (62, 207, 142),
}

# ----------------------------- FUENTES --------------------------------
def _first(paths):
    for p in paths:
        if os.path.exists(p):
            return p
    return None


WIN_FONTS = os.path.join(os.environ.get("WINDIR", ""), "Fonts")

FONT_SANS = _first([
    os.path.join(WIN_FONTS, "segoeui.ttf"),
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
])
FONT_SEMI = _first([
    os.path.join(WIN_FONTS, "seguisb.ttf"),
    os.path.join(WIN_FONTS, "segoeuib.ttf"),
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
])
FONT_MONO = _first([
    os.path.join(WIN_FONTS, "consola.ttf"),
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    "/System/Library/Fonts/Menlo.ttc",
])

PATHS = {"sans": FONT_SANS, "semi": FONT_SEMI, "mono": FONT_MONO}


@lru_cache(maxsize=None)
def _font_px(kind, px):
    path = PATHS[kind]
    if path:
        return ImageFont.truetype(path, px)
    try:
        return ImageFont.load_default(size=px)
    except TypeError:  # Pillow antiguo
        return ImageFont.load_default()


def fnt(kind, px):
    return _font_px(kind, int(px * S))


# ----------------------------- TEXTO ----------------------------------
def draw_tracked(d, xy, text, font, fill, tracking=0.0):
    x, y = xy
    step = tracking * S
    for ch in text:
        d.text((x, y), ch, font=font, fill=fill, anchor="ls")
        x += d.textlength(ch, font=font) + step


def tracked_width(d, text, font, tracking=0.0):
    if not text:
        return 0.0
    return (sum(d.textlength(ch, font=font) for ch in text)
            + tracking * S * (len(text) - 1))


def draw_center(d, cx, baseline, text, font, fill, tracking=0.0):
    w = tracked_width(d, text, font, tracking)
    draw_tracked(d, (cx * S - w / 2, baseline * S), text, font, fill, tracking)


def initials(name):
    parts = [p for p in name.replace("-", " ").split() if p]
    if len(parts) >= 2:
        return (parts[0][0] + parts[1][0]).upper()
    caps = [ch for ch in name if ch.isupper()]
    if len(caps) >= 2:
        return (caps[0] + caps[1]).upper()
    return name[:2].upper()


# --------------------------- RENDER BASE -------------------------------
def layer():
    return Image.new("RGBA", (CW, CH), (0, 0, 0, 0))


def over(base, lay):
    return Image.alpha_composite(base, lay)


def base_canvas(accent, glow_cx=1200, glow_cy=190, glow_alpha=0.50):
    img = Image.new("RGBA", (CW, CH), BG + (255,))

    mask = Image.new("L", (CW, CH), 0)
    md = ImageDraw.Draw(mask)
    cx, cy = int(glow_cx * S), int(glow_cy * S)
    md.ellipse([cx - 420 * S, cy - 300 * S, cx + 420 * S, cy + 300 * S], fill=105)
    mask = mask.filter(ImageFilter.GaussianBlur(150 * S))
    glow = Image.new("RGBA", (CW, CH), accent + (0,))
    glow.putalpha(mask.point(lambda v: int(v * glow_alpha)))
    img = Image.alpha_composite(img, glow)

    rad = Image.radial_gradient("L").resize((CW, CH), Image.BILINEAR)
    dark = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    dark.putalpha(rad.point(lambda v: int(v * 0.55)))
    img = Image.alpha_composite(img, dark)

    noise = Image.effect_noise((CW, CH), 20).convert("L")
    grain = Image.merge("RGBA", (noise, noise, noise, Image.new("L", (CW, CH), 7)))
    return Image.alpha_composite(img, grain)


def text_block(img, c, accent, cx=TEXT_CX, rule=True):
    d = ImageDraw.Draw(img)
    draw_center(d, cx, 146, c.tagline, fnt("mono", MICRO_PX), accent, tracking=2.6)
    draw_center(d, cx, 222, c.name, fnt("semi", NAME_PX), INK)
    draw_center(d, cx, 264, c.role, fnt("sans", ROLE_PX), MUTED)
    if rule:
        w = 56
        d.line([((cx - w / 2) * S, 298 * S), ((cx + w / 2) * S, 298 * S)],
               fill=accent, width=max(1, int(2.0 * S)))
    return img


def handle(img, text):
    if not text:
        return img
    d = ImageDraw.Draw(img)
    d.text(((W - 96) * S, (H - 30) * S), text, font=fnt("mono", 11),
           fill=(96, 102, 114), anchor="rs")
    return img


# ---------------------------- PLANTILLAS -------------------------------
def t_monograma(base, c, accent):
    g, d = layer(), None
    d = ImageDraw.Draw(g)
    f = fnt("semi", 300)
    d.text((1255 * S, 200 * S), initials(c.name), font=f, fill=(255, 255, 255, 10),
           stroke_width=1 * S, stroke_fill=(255, 255, 255, 34), anchor="mm")
    d.line([(1005 * S, 118 * S), (1005 * S, 278 * S)],
           fill=(255, 255, 255, 26), width=1 * S)
    d.rectangle([(999 * S, 188 * S), (1005 * S, 208 * S)], fill=accent + (255,))
    base = over(base, g)
    return text_block(base, c, accent, cx=TEXT_CX, rule=True)


def t_blueprint(base, c, accent):
    g = layer()
    d = ImageDraw.Draw(g)
    step, major = 24 * S, 120 * S
    for x in range(0, CW, step):
        d.line([(x, 0), (x, CH)], fill=(255, 255, 255, 4 if x % major else 9), width=1)
    for y in range(0, CH, step):
        d.line([(0, y), (CW, y)], fill=(255, 255, 255, 4 if y % major else 9), width=1)

    inset, L = 40, 26
    corners = [(inset, inset, 1, 1), (W - inset, inset, -1, 1),
               (inset, H - inset, 1, -1), (W - inset, H - inset, -1, -1)]
    for x, y, sx, sy in corners:
        d.line([(x * S, y * S), ((x + sx * L) * S, y * S)],
               fill=(255, 255, 255, 55), width=1 * S)
        d.line([(x * S, y * S), (x * S, (y + sy * L) * S)],
               fill=(255, 255, 255, 55), width=1 * S)

    cx, cy = 1275, 198
    d.ellipse([(cx - 38) * S, (cy - 38) * S, (cx + 38) * S, (cy + 38) * S],
              outline=accent + (80,), width=1 * S)
    d.line([((cx - 58) * S, cy * S), ((cx + 58) * S, cy * S)],
           fill=(255, 255, 255, 38), width=1 * S)
    d.line([(cx * S, (cy - 58) * S), (cx * S, (cy + 58) * S)],
           fill=(255, 255, 255, 38), width=1 * S)
    d.ellipse([(cx - 3) * S, (cy - 3) * S, (cx + 3) * S, (cy + 3) * S], fill=accent + (255,))
    base = over(base, g)
    return text_block(base, c, accent, cx=TEXT_CX, rule=False)


def t_orbita(base, c, accent):
    g = layer()
    d = ImageDraw.Draw(g)
    cx, cy = 1280, 198
    for rx, ry, a in [(250, 132, 50), (196, 104, 32), (142, 76, 20)]:
        d.ellipse([(cx - rx) * S, (cy - ry) * S, (cx + rx) * S, (cy + ry) * S],
                  outline=(255, 255, 255, a), width=1 * S)

    ang = math.radians(-38)
    x, y = cx + 250 * math.cos(ang), cy + 132 * math.sin(ang)
    d.ellipse([(x - 7) * S, (y - 7) * S, (x + 7) * S, (y + 7) * S], fill=accent + (255,))
    d.ellipse([(x - 14) * S, (y - 14) * S, (x + 14) * S, (y + 14) * S],
              outline=accent + (90,), width=1 * S)

    ang = math.radians(150)
    x, y = cx + 196 * math.cos(ang), cy + 104 * math.sin(ang)
    d.ellipse([(x - 3) * S, (y - 3) * S, (x + 3) * S, (y + 3) * S],
              fill=(255, 255, 255, 180))
    base = over(base, g)
    return text_block(base, c, accent, cx=TEXT_CX, rule=True)


def t_marco(base, c, accent):
    g = layer()
    d = ImageDraw.Draw(g)
    inset, L = 44, 40
    d.rectangle([inset * S, inset * S, (W - inset) * S, (H - inset) * S],
                outline=(255, 255, 255, 22), width=1 * S)
    for x, y, sx, sy in [(inset, inset, 1, 1), (W - inset, H - inset, -1, -1)]:
        d.line([(x * S, y * S), ((x + sx * L) * S, y * S)],
               fill=accent + (230,), width=max(1, int(2 * S)))
        d.line([(x * S, y * S), (x * S, (y + sy * L) * S)],
               fill=accent + (230,), width=max(1, int(2 * S)))
    d.rectangle([(W - inset - 14) * S, (inset + 2) * S,
                 (W - inset - 2) * S, (inset + 14) * S], fill=accent + (255,))
    base = over(base, g)
    return text_block(base, c, accent, cx=W / 2, rule=True)


def t_tipografica(base, c, accent):
    g = layer()
    d = ImageDraw.Draw(g)
    word = c.name.split()[0][:4].upper()
    d.text((1580 * S, 300 * S), word, font=fnt("semi", 240),
           fill=(255, 255, 255, 9), stroke_width=1 * S,
           stroke_fill=(255, 255, 255, 20), anchor="rs")
    base = over(base, g)
    return text_block(base, c, accent, cx=TEXT_CX, rule=True)


def t_senal(base, c, accent):
    g = layer()
    d = ImageDraw.Draw(g)
    pts = [((i / 400) * W * S, (332 + 14 * math.sin((i / 400) * W / 72)) * S)
           for i in range(401)]
    d.line(pts, fill=accent + (135,), width=max(1, int(2.1 * S)), joint="curve")
    pts2 = [((i / 400) * W * S, (318 + 8 * math.sin((i / 400) * W / 72 + 2.0)) * S)
            for i in range(401)]
    d.line(pts2, fill=(255, 255, 255, 30), width=1 * S, joint="curve")
    base = over(base, g)
    return text_block(base, c, accent, cx=TEXT_CX, rule=False)


def t_hex(base, c, accent):
    """Dump hexadecimal de `c.secret` en UTF-8. Sin nombre visible."""
    g = layer()
    d = ImageDraw.Draw(g)
    step = 44 * S
    for x in range(0, CW, step):
        d.line([(x, 0), (x, CH)], fill=(255, 255, 255, 4), width=1)
    for y in range(0, CH, step):
        d.line([(0, y), (CW, y)], fill=(255, 255, 255, 4), width=1)
    base = over(base, g)

    d = ImageDraw.Draw(base)
    f_cmd = fnt("mono", 19)
    f_hex = fnt("mono", 18)
    f_cap = fnt("mono", 12)

    data = c.secret.encode("utf-8")
    rows = [data[i:i + 16] for i in range(0, len(data), 16)]
    prompt = "nodo:~$"
    cmd = "od -A x -t x1 identidad.utf8"
    cap = f"UTF-8 · {len(data)} BYTES"

    widths = [d.textlength(f"{prompt} {cmd}", font=f_cmd)]
    for i, row in enumerate(rows):
        line = f"{i * 16:06x}  " + " ".join(f"{b:02x}" for b in row)
        widths.append(d.textlength(line, font=f_hex))
    widths.append(d.textlength(cap, font=f_cap))
    x0 = (CW - max(widths)) / 2

    y_cmd = 132
    d.text((x0, y_cmd * S), prompt, font=f_cmd, fill=accent, anchor="ls")
    x_cmd = x0 + d.textlength(prompt + " ", font=f_cmd)
    d.text((x_cmd, y_cmd * S), cmd, font=f_cmd, fill=INK, anchor="ls")
    cur_x = x_cmd + d.textlength(cmd, font=f_cmd) + 10 * S
    d.rectangle([cur_x, (y_cmd - 15) * S, cur_x + 10 * S, (y_cmd + 3) * S], fill=accent)

    y_hex0 = 188
    for i, row in enumerate(rows):
        y = y_hex0 + i * 32
        off = f"{i * 16:06x}"
        d.text((x0, y * S), off, font=f_hex, fill=DIM, anchor="ls")
        xb = x0 + d.textlength(off + "  ", font=f_hex)
        d.text((xb, y * S), " ".join(f"{b:02x}" for b in row), font=f_hex,
               fill=(214, 222, 233), anchor="ls")

    y_cap = y_hex0 + len(rows) * 32 + 18
    draw_tracked(d, (x0, y_cap * S), cap, f_cap, DIM, tracking=2.2)
    return base


TEMPLATES = {
    "monograma": {"title": "Monograma", "accent": PALETTE["blue"],
                  "glow": (1280, 198), "glow_alpha": 0.50, "fn": t_monograma},
    "blueprint": {"title": "Blueprint", "accent": PALETTE["cyan"],
                  "glow": (1275, 198), "glow_alpha": 0.30, "fn": t_blueprint},
    "orbita": {"title": "Órbita", "accent": PALETTE["violet"],
               "glow": (1280, 198), "glow_alpha": 0.45, "fn": t_orbita},
    "marco": {"title": "Marco", "accent": PALETTE["amber"],
              "glow": (792, 190), "glow_alpha": 0.30, "fn": t_marco},
    "tipografica": {"title": "Tipográfica", "accent": PALETTE["blue"],
                    "glow": (1350, 240), "glow_alpha": 0.38, "fn": t_tipografica},
    "senal": {"title": "Señal", "accent": PALETTE["green"],
              "glow": (1200, 300), "glow_alpha": 0.34, "fn": t_senal},
    "hex": {"title": "Hex", "accent": PALETTE["green"],
            "glow": (1000, 198), "glow_alpha": 0.18, "fn": t_hex},
}
ORDER = ["monograma", "blueprint", "orbita", "marco", "tipografica", "senal", "hex"]


# ----------------------------- SALIDA ---------------------------------
@dataclass
class Content:
    name: str
    role: str
    tagline: str
    handle: str = ""
    secret: str = "NodoSapien · IA"


DEFAULT = Content(
    name="NodoSapien",
    role="Inteligencia artificial aplicada",
    tagline="EXPLORAR · CONSTRUIR · COMPARTIR",
    handle="github.com/NodoSapien",
    secret="NodoSapien · IA",
)


def render(slug, content, out_dir):
    t = TEMPLATES[slug]
    base = base_canvas(t["accent"], *t["glow"], glow_alpha=t["glow_alpha"])
    img = t["fn"](base, content, t["accent"])
    img = handle(img, content.handle)
    img = img.convert("RGB").resize((W, H), Image.LANCZOS)
    path = os.path.join(out_dir, f"{ORDER.index(slug) + 1:02d}_{slug}.png")
    img.save(path, "PNG", optimize=True)
    print(f"OK {path}")
    return path


def contact_sheet(paths, out_path):
    cols = 2
    rows = math.ceil((len(paths) + 1) / cols)  # +1 tarjeta de marca
    cw, ch = 792, 198
    label_h, gap, margin = 30, 18, 24
    sw = margin * 2 + cw * cols + gap * (cols - 1)
    sh = margin * 2 + (ch + label_h) * rows + gap * (rows - 1)
    sheet = Image.new("RGB", (sw, sh), (10, 11, 14))
    d = ImageDraw.Draw(sheet)
    f = _font_px("mono", 13)

    for i in range(cols * rows):
        r, col = divmod(i, cols)
        x = margin + col * (cw + gap)
        y = margin + r * (ch + label_h + gap)

        if i < len(paths):
            slug = ORDER[i]
            t = TEMPLATES[slug]
            thumb = Image.open(paths[i]).resize((cw, ch), Image.LANCZOS)
            sheet.paste(thumb, (x, y + label_h))
            d.rectangle([x, y + label_h, x + cw - 1, y + label_h + ch - 1],
                        outline=(30, 34, 42))
            d.ellipse([x, y + 7, x + 8, y + 15], fill=t["accent"])
            d.text((x + 16, y + 3), f"{i + 1:02d}  {t['title'].upper()}",
                   font=f, fill=(190, 196, 208))
        else:
            d.rectangle([x, y + label_h, x + cw - 1, y + label_h + ch - 1],
                        fill=(12, 14, 19), outline=(30, 34, 42))
            d.line([(x + cw / 2 - 20, y + label_h + ch / 2 - 42),
                    (x + cw / 2 + 20, y + label_h + ch / 2 - 42)],
                   fill=(76, 141, 255), width=2)
            d.text((x + cw / 2, y + label_h + ch / 2 - 8), "NodoSapien",
                   font=_font_px("semi", 26), fill=(210, 216, 226), anchor="mm")
            d.text((x + cw / 2, y + label_h + ch / 2 + 28), "BANNER KIT",
                   font=_font_px("mono", 12), fill=(120, 128, 142), anchor="mm")

    sheet.save(out_path, "PNG", optimize=True)
    print(f"OK {out_path}")


def main():
    p = argparse.ArgumentParser(description="LinkedIn Banner Kit — NodoSapien")
    p.add_argument("--template", choices=ORDER, help="Genera solo esta plantilla")
    p.add_argument("--name", default=DEFAULT.name)
    p.add_argument("--role", default=DEFAULT.role)
    p.add_argument("--tagline", default=DEFAULT.tagline)
    p.add_argument("--handle", default=DEFAULT.handle)
    p.add_argument("--secret", default=DEFAULT.secret,
                   help="Texto que se codifica en la plantilla hex")
    p.add_argument("--out", default=os.path.join(HERE, "examples"))
    p.add_argument("--no-sheet", action="store_true")
    args = p.parse_args()

    os.makedirs(args.out, exist_ok=True)
    content = Content(args.name, args.role, args.tagline, args.handle, args.secret)

    if args.template:
        render(args.template, content, args.out)
        return

    paths = [render(slug, content, args.out) for slug in ORDER]
    if not args.no_sheet:
        contact_sheet(paths, os.path.join(HERE, "contact-sheet.png"))


if __name__ == "__main__":
    main()

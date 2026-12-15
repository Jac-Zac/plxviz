"""The house style's tokens.

The values serve one look: vertical bars side by side for comparisons, and a clear
style with one claim per figure as a serif title, one accent on the point and direct labels.
"""
from __future__ import annotations

import contextvars
import math
from dataclasses import dataclass


# ---- surfaces and ink: Parallax's light tokens (parallax.ai) on a white figure, green-black ink
BG = "#FFFFFF"        # figure background: white
CARD = "#F4F1EA"      # quote cards: Parallax cream
CARD_LIGHT = "#FDFCF9"  # code / tool cards
EP_CARD = "#F3F5F2"   # episode cards (with a hairline border): Parallax paper, lightened
CODE_BG = "#E9EDE8"   # mono blocks inside cards
SURFACE = "#ECE9E2"   # empty heatmap cell, low end of sequential scales
INK = "#111411"       # titles, emphasized numbers
INK2 = "#303631"      # labels, body text
MUTED = "#606A63"     # subtitles, ticks, notes
FAINT = "#5E6761"     # small uppercase labels, secondary code text (4.5:1 on the cream cards)
GRID = "#E1E6E1"      # gridlines
AXIS = "#B3BBB4"      # axis lines (vertical bars), connectors
RULE = "#CFD6D0"      # card borders, rules
INK_ON_FILL, INK2_ON_FILL = "#111411", "#303631"  # dark text on a light fill, whatever the page

# ---- named colors. Color carries meaning across a write-up (viz.colors assigns them by role):
#   gray  = the control (the baseline, the untrained model), like everything else that isn't the point
#   gold (Parallax's accent), blue, sage, purple (plum), coral (orange) = the interventions, in that order
#   gray  = everything else, muted (gray-light and gray-dark tell muted series apart in a legend)
#   blue / beige / coral also mark good / neutral / bad outcomes in an outcome chart
# Accessibility (tests/test_access.py holds these): the control and intervention colors reach 3:1 against the white
# background (the light gray control is context, labeled like every bar). The control and the first three
# intervention colors stay at least 10 CIEDE2000 apart for normal
# vision and the red-green color blindnesses (blue and sage come closer for the rare tritanopia); purple and orange
# share hues with blue and gold for red-green color blindness, so a figure with four or five interventions leans
# on its labels, and the checks say so. The light grays are context, so values on them are always labeled.
PALETTE: dict[str, str] = {
    "gold": "#A37F1F",
    "coral": "#B8664E",
    "blue": "#557E98",
    "sage": "#668574",
    "beige": "#EADDC2",
    "gray": "#BEC5BF",
    "dark": "#4E5650",
    "mid": "#848D86",
    "plum": "#88719A",
    "purple": "#88719A",
    "orange": "#B8664E",
    "ochre": "#A37F1F",  # the old name for gold
    "olive": "#507207",
    "vibrant-coral": "#BC421B",
    "vibrant-mint": "#007862",
    "vibrant-indigo": "#3543C1",
    "vibrant-berry": "#78124F",
    "vibrant-violet": "#9670E8",
    "gray-light": "#D6DCD6",
    "gray-dark": "#A2ABA4",
    "light-blue": "#AFC4D3",
    "deep-blue": "#41667E",
    "navy": "#2B475A",
    "light-sage": "#A8BBB1",
    "deep-sage": "#56705F",
    "light-coral": "#EDB9A4",
    "clay": "#94503A",
    "ink": INK,
    "ink2": INK2,
    "muted": MUTED,
}

# Pale fills for tiles and backgrounds (text on them stays ink).
TINT: dict[str, str] = {
    "gold": "#EDE0BD",
    "coral": "#F3D9CD",
    "beige": "#EFE8DD",
    "gray": "#E4E8E3",
    "blue": "#DDE5EE",
    "sage": "#DCE7DF",
    "surface": SURFACE,
}

# Default order when several series need colors and no roles were given: the intervention colors in order. Series
# past the fifth are muted: mute what isn't the point.
SERIES = ["gold", "blue", "sage", "plum", "coral"]
VIBRANT = ["vibrant-coral", "vibrant-mint", "vibrant-indigo", "vibrant-berry", "vibrant-violet"]
MUTED_SHADES = ["gray", "gray-light", "gray-dark"]  # muted series in turn, so a legend can tell them apart

# Ordered conditions (doses, sizes, steps): light to dark in the accent's hue.
RAMP = ("light-blue", "blue", "navy")

# Outcome colors, for a chart whose segments are results rather than conditions (right, unsure, wrong).
OUTCOMES = {"bad": "coral", "neutral": "beige", "good": "blue"}

# Darker fills for "strong" tiles, so white text on them reaches 4.5:1.
STRONG = {"blue": "deep-blue", "coral": "clay", "sage": "deep-sage"}

# Color scales for matrices (heatmap, mtmm) and shaded tokens, drawn in OKLCH so their tints stay clean: lightness
# runs evenly from the light end to the deep end while chroma rises quickly, and each hue eases from its light tints
# to its deep end, so light oranges read as peach rather than pink. Per scale: the hue of the light tints, the hue at
# the deep end, and the chroma there. A one-tone scale starts at a light tint of its hue (SCALE_START along the
# ramp), so its palest cells still show on white; the diverging scale meets at a light neutral and deepens toward
# its two tones. Any other color makes a scale of its own hue and chroma.
SCALES: dict[str, tuple[float, float, float]] = {
    "gold": (95, 78, 0.12),
    "coral": (62, 38, 0.14),
    "blue": (228, 248, 0.10),
    "sage": (172, 160, 0.075),
    "green": (152, 146, 0.12),
}
SCALE_L = (0.975, 0.47)  # lightness at the light end and at the deep end (the dark theme runs dark to light)
SCALE_START = 0.08

# ---- type
SERIF = "'Iowan Old Style', 'Iowan Old Style BT', Georgia, serif"
SANS = "Inter, 'Helvetica Neue', Arial, sans-serif"  # Parallax's text face
MONO = "'JetBrains Mono', Menlo, monospace"
FAMILIES = {"serif": SERIF, "sans": SANS, "mono": MONO}
LABEL_FONT = "sans"  # Labels use Inter by default; editorial headings use the serif stack.


def family(f: str) -> str:
    """The font family to draw with: "sans" is the label font, which vl.set_defaults(font=...) picks."""
    return LABEL_FONT if f == "sans" else f
GOOGLE_FONTS = ("https://fonts.googleapis.com/css2?family=Inter:ital,opsz,wght@0,14..32,400;0,14..32,500;0,14..32,600;"
                "0,14..32,700;1,14..32,400&family=JetBrains+Mono:wght@400;600&display=swap")

# ---- figure geometry (CSS px; PNGs render at 2x)
WIDTH = 960           # content width; the figure is WIDTH + 2 * PAD_X wide (1008 px, 2016 px at 2x)
PAD_X = 24
PAD_TOP = 22
PAD_BOTTOM = 18

# header: left-aligned serif claim title, muted sans subtitle
TITLE_SIZE = 22
SUBTITLE_SIZE = 13.5
HEADER_GAP = 14       # header -> legend/body
LEGEND_SIZE = 13
LEGEND_GAP = 12       # legend -> body

TICK_SIZE = 12
MIN_TEXT = 12        # no text smaller than this, at 1x


# ---- sizes: where a figure goes
@dataclass(frozen=True)
class Size:
    """A destination. width: the whole figure in layout px; plot: the body height that bar, line, scatter and
    distribution charts share, so figures of one size line up; title: the claim title size; height: pad to this
    total height (slides); inches: the printed width, None on screens; scale: PNG pixels per layout px on screens
    (print sizes render at 300 dpi). Text keeps its px sizes, so a narrower layout prints larger."""
    width: float
    plot: float
    title: float
    height: float | None = None
    inches: float | None = None
    scale: float = 2


SIZES: dict[str, Size] = {
    "screen": Size(width=1008, plot=300, title=22),                          # posts, web pages, artifacts: 2016 px
    "slide": Size(width=640, plot=230, title=22, height=360, scale=3),       # a full 16:9 slide: 1920 x 1080 px
    "paper": Size(width=748, plot=270, title=16, inches=6.75),               # two-column paper, full text width
    "column": Size(width=360, plot=210, title=15, inches=3.25),              # one column of it; text prints at 8 pt
}
DPI = 300

_size: contextvars.ContextVar[Size | None] = contextvars.ContextVar("viz_size", default=None)


def size_of(s: str | Size | None) -> Size:
    if isinstance(s, Size):
        return s
    if s is None:
        return SIZES["screen"]
    if s not in SIZES:
        raise ValueError(f"unknown size {s!r}; use one of: {', '.join(SIZES)}, or a viz.Size(...)")
    return SIZES[s]


def current_size() -> Size:
    """The size of the figure being drawn (screen outside a figure)."""
    return _size.get() or SIZES["screen"]


def color(c: str | None, default: str = "blue") -> str:
    """Resolve a palette name ('coral', 'light-blue', ...), a role name ('control', 'intervention', 'second', ...)
    or pass a hex color through."""
    if c is None:
        c = default
    if c.startswith(("#", "rgb")) or c in ("none", "transparent", "white"):
        return c
    key = c.lower().replace("_", "-").replace(" ", "-")
    if key in PALETTE:
        return PALETTE[key]
    from .colors import ALIASES, ROLES  # a role name: "control", "intervention", "second", ...
    key = ALIASES.get(key, key)
    if key in ROLES:
        return PALETTE[ROLES[key]]
    raise ValueError(f"unknown color {c!r}; use a hex value or one of: {', '.join(PALETTE)}")


def tint(c: str) -> str:
    """Pale version of a palette color for backgrounds (falls back to mixing with the background)."""
    key = c.lower()
    if key in TINT:
        return TINT[key]
    return mix(color(c), BG, 0.72)


def mix(a: str, b: str, t: float) -> str:
    """Linear sRGB mix: t=0 gives a, t=1 gives b."""
    pa, pb = _rgb(a), _rgb(b)
    return "#" + "".join(f"{round(pa[i] + (pb[i] - pa[i]) * t):02X}" for i in range(3))


def oklch(c: str) -> tuple[float, float, float]:
    """A color in OKLCH: lightness from 0 to 1, chroma, and hue in degrees."""
    lin = [(v / 255) / 12.92 if v / 255 <= 0.04045 else ((v / 255 + 0.055) / 1.055) ** 2.4 for v in _rgb(c)]
    lms = [sum(k * v for k, v in zip(row, lin)) ** (1 / 3) for row in _OK_LMS]
    L, a, b = (sum(k * v for k, v in zip(row, lms)) for row in _OK_LAB)
    return L, math.hypot(a, b), math.degrees(math.atan2(b, a)) % 360


def from_oklch(L: float, C: float, H: float) -> str:
    """The color at this OKLCH lightness, chroma and hue, clipped to what a screen shows."""
    a, b = C * math.cos(math.radians(H)), C * math.sin(math.radians(H))
    lms = [(L + p * a + q * b) ** 3 for p, q in _OK_INV]
    lin = [sum(k * v for k, v in zip(row, lms)) for row in _OK_RGB]
    gam = [12.92 * v if v <= 0.0031308 else 1.055 * max(v, 0) ** (1 / 2.4) - 0.055 for v in lin]
    return "#" + "".join(f"{round(255 * min(max(v, 0.0), 1.0)):02X}" for v in gam)


_OK_LMS = ((0.4122214708, 0.5363325363, 0.0514459929), (0.2119034982, 0.6806995451, 0.1073969566),
           (0.0883024619, 0.2817188376, 0.6299787005))
_OK_LAB = ((0.2104542553, 0.7936177850, -0.0040720468), (1.9779984951, -2.4285922050, 0.4505937099),
           (0.0259040371, 0.7827717662, -0.8086757660))
_OK_INV = ((0.3963377774, 0.2158037573), (-0.1055613458, -0.0638541728), (-0.0894841775, -1.2914855480))
_OK_RGB = ((4.0767416621, -3.3077115913, 0.2309699292), (-1.2684380046, 2.6097574011, -0.3413193965),
           (-0.0041960863, -0.7034186147, 1.7076147010))


def tone(name: str, t: float) -> str:
    """A scale's color t of the way along its ramp, from the light end (0) to the deep end (1)."""
    name = {"orange": "coral"}.get(name, name)
    if name in SCALES:
        h0, h1, c1 = SCALES[name]
    else:
        _, c1, h0 = oklch(color(name))
        h1 = h0
    l0, l1 = SCALE_L
    return from_oklch(l0 + (l1 - l0) * t, c1 * t ** 0.75, h0 + (h1 - h0) * t)


def _rgb(h: str) -> tuple[int, int, int]:
    h = color(h).lstrip("#")
    if len(h) == 3:
        h = "".join(ch * 2 for ch in h)
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def luminance(c: str) -> float:
    """WCAG relative luminance, used to pick white or ink text on a fill."""
    def ch(v: int) -> float:
        s = v / 255
        return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4
    r, g, b = _rgb(c)
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def text_on(fill: str, soft: bool = False) -> str:
    """Text color for a fill: white or ink, whichever contrasts more, and black when neither reaches 4.5:1.
    soft=True gives the quieter color for secondary lines when it still reaches 4.5:1."""
    from .access import contrast
    main = max(("#FFFFFF", INK_ON_FILL), key=lambda t: contrast(t, fill))
    if contrast(main, fill) < 4.5:
        main = max(("#FFFFFF", "#000000"), key=lambda t: contrast(t, fill))
    if soft:
        quiet = mix(main, fill, 0.15) if main == "#FFFFFF" else INK2_ON_FILL
        if contrast(quiet, fill) >= 4.5:
            return quiet
    return main


def ramp(n: int) -> list[str]:
    """n colors from light to dark in the accent's hue, for ordered conditions."""
    lo, mid_, hi = (color(c) for c in RAMP)
    if n == 1:
        return [mid_]
    out = []
    for k in range(n):
        t = k / (n - 1)
        out.append(mix(lo, mid_, t * 2) if t <= 0.5 else mix(mid_, hi, (t - 0.5) * 2))
    return out


def readable(c: str, bg: str | None = None, ratio: float = 4.5) -> str:
    """The color itself if text in it reaches `ratio` against bg, else the closest shade toward the ink that does."""
    from .access import contrast
    c, bg = color(c), bg or BG
    for k in range(21):
        out = mix(c, INK, k / 20)
        if contrast(out, bg) >= ratio:
            return out
    return INK


def strong_fill(c: str) -> str:
    """A fill dark enough for white text: the palette's deep variant, else the color darkened until it is."""
    key = c.lower().replace("_", "-").replace(" ", "-")
    out = color(STRONG.get(key, c))
    return out if text_on(out) == "#FFFFFF" else readable(out, "#FFFFFF")


# ---- themes: viz.set_defaults(theme="dark") draws for a dark page (slides, dark-mode docs), in parallax.ai's dark tokens. The five intervention
# colors read on both; the grays dim so "not the point" still recedes, and the ordered ramp runs dim to bright.
THEME = "light"
_TOKENS = ("BG", "CARD", "CARD_LIGHT", "EP_CARD", "CODE_BG", "SURFACE", "INK", "INK2", "MUTED", "FAINT", "GRID",
           "AXIS", "RULE")
_LIGHT = {k: globals()[k] for k in _TOKENS}
_DARK = {"BG": "#111411", "CARD": "#171C19", "CARD_LIGHT": "#111411", "EP_CARD": "#171C19", "CODE_BG": "#202722",
         "SURFACE": "#202722", "INK": "#EFF1E9", "INK2": "#CBD0C9", "MUTED": "#A9B0AA", "FAINT": "#A9B0AA",
         "GRID": "#272E29", "AXIS": "#3E4740", "RULE": "#343C36"}  # Parallax's dark tokens
_PALETTE_LIGHT, _TINT_LIGHT, _RAMP_LIGHT = dict(PALETTE), dict(TINT), RAMP
_PALETTE_DARK = {"gold": "#C69214", "ochre": "#C69214", "gray": "#565F58", "gray-light": "#444B46",
                 "gray-dark": "#6B746D", "beige": "#665E4C", "dark": "#CBD0C9", "mid": "#8A938C",
                 "vibrant-coral": "#FF916C", "vibrant-mint": "#42E2C3", "vibrant-indigo": "#8D9DFF",
                 "vibrant-berry": "#FF4986", "vibrant-violet": "#ECC4FA"}
_SCALE_L_LIGHT, _SCALE_L_DARK = SCALE_L, (0.29, 0.78)


def use_theme(name: str) -> None:
    """Switch every token to the light (default) or dark theme."""
    global THEME, RAMP, SCALE_L
    if name not in ("light", "dark"):
        raise ValueError(f"theme={name!r}: use 'light' or 'dark'")
    globals().update(_LIGHT if name == "light" else _DARK)
    PALETTE.clear()
    PALETTE.update(_PALETTE_LIGHT)
    TINT.clear()
    if name == "light":
        TINT.update(_TINT_LIGHT)
        RAMP, SCALE_L = _RAMP_LIGHT, _SCALE_L_LIGHT
    else:
        PALETTE.update(_PALETTE_DARK)
        TINT.update({k: mix(PALETTE[k], BG, 0.72) for k in ("gold", "coral", "beige", "gray", "blue", "sage")})
        TINT["surface"] = SURFACE
        RAMP, SCALE_L = ("navy", "blue", "light-blue"), _SCALE_L_DARK
    THEME = name

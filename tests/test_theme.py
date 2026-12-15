"""The dark theme: every color switches and switches back, text keeps its contrast, and no color hides elsewhere."""
from __future__ import annotations

import itertools
import re
from pathlib import Path

import pytest

import viz
from viz import access
from viz import theme as th


@pytest.fixture(autouse=True)
def light():
    yield
    viz.set_defaults(theme="light")


def state():
    return {k: getattr(th, k) for k in th._TOKENS}, dict(th.PALETTE), dict(th.TINT), dict(th.SCALES), th.RAMP


def test_dark_and_back_restores_every_color():
    before = state()
    viz.set_defaults(theme="dark")
    assert th.BG == "#111411" and state() != before
    viz.set_defaults(theme="light")
    assert state() == before
    with pytest.raises(ValueError):
        viz.set_defaults(theme="sepia")


def test_dark_text_and_marks_reach_their_contrast():
    viz.set_defaults(theme="dark")
    assert th.color("intervention") == th.color("ochre") == "#C69214"
    for ink in ("INK", "INK2", "MUTED", "FAINT"):
        for bg in ("BG", "CARD", "EP_CARD", "CODE_BG"):
            assert access.contrast(getattr(th, ink), getattr(th, bg)) >= 4.5, (ink, bg)
    for name in th.SERIES:
        assert access.contrast(th.color(name), th.BG) >= 3, name
    for name in ("deep-blue", "clay"):  # the code card's parameter and string colors
        assert access.contrast(th.readable(name, th.CARD_LIGHT), th.CARD_LIGHT) >= 4.5


@pytest.mark.parametrize("theme", ["light", "dark"])
def test_vibrant_categories_on_their_surfaces(theme):
    viz.set_defaults(theme=theme)
    colors = [th.color(c) for c in viz.PALETTES["vibrant"]]
    for c in colors:
        for bg in (th.BG, th.CARD):
            assert access.contrast(c, bg) >= 3
        assert access.contrast(th.text_on(c), c) >= 4.5
    for a, b in itertools.combinations(colors, 2):
        assert access.worst_delta_e(a, b)[0] >= 10, (a, b)


@pytest.mark.parametrize("theme", ["light", "dark"])
def test_vibrant_scatter_dots_keep_their_colors_and_opacity(theme):
    viz.set_defaults(theme=theme)
    colors = [th.color(c) for c in viz.PALETTES["vibrant"]]
    groups = {name: [(i, i)] for i, name in enumerate("ABCDE")}
    fig = viz.scatter(groups, colors=viz.PALETTES["vibrant"], title="Five groups")
    dots = re.findall(r"<circle [^>]+>", fig.body(960).svg)
    assert len(dots) == len(colors)
    for dot, color in zip(dots, colors):
        assert f'fill="{color}"' in dot and "opacity" not in dot
    assert not any("accent colors" in issue for issue in fig.check())

    mixed = viz.scatter({"A": [(1, 2)], "B": [(2, 1)]}, colors=[colors[-1].lower(), "gold"])
    vibrant, gold = re.findall(r"<circle [^>]+>", mixed.body(960).svg)
    assert "opacity" not in vibrant and 'fill-opacity="0.72"' in gold


def test_every_color_lives_in_the_theme():
    """A hex color written in a chart would stay the same in the dark theme."""
    src = Path(viz.__file__).parent
    for p in src.rglob("*.py"):
        if p.name not in ("theme.py", "access.py", "render.py"):
            assert not re.findall(r"[\"']#[0-9A-Fa-f]{6}[\"']", p.read_text()), p.name


def test_the_gallery_follows_its_own_rules_in_the_dark_theme():
    """Including after the light gallery: a theme's colors are compared only with that theme's earlier figures."""
    from viz import checks
    from viz.gallery import figures
    for name, fig in figures().items():
        checks.check(fig, name, record=True)
    viz.set_defaults(theme="dark")
    try:
        for name, fig in figures().items():
            assert checks.check(fig, name) == [], name
            assert th.BG in fig.svg()
    finally:
        checks.reset()

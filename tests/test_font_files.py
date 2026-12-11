"""Saving closes the vendored font files (issue #5). An SVG embeds the fonts cut down to its characters and a PDF
embeds static instances of those cuts, so both read the font files. The PDF renders through Chromium."""
from __future__ import annotations

import gc
import warnings
from pathlib import Path

import pytest

import viz as vl
from viz import render
from viz import text, theme


def test_serif_svg_uses_local_face_and_serif_halo_has_outlines():
    # A serif title can even mention a bundled font's name without embedding that font.
    fragment = f'<text font-family="{theme.SERIF}">Inter</text>'
    assert render.font_face_css(fragment) == ""
    styles = [{"family": theme.SERIF, "weight": "700", "style": "italic", "size": "20px"}]
    [path] = render.outline_paths([[[0, "A", 0, 0, 0]]], styles, {})
    assert path.startswith("M") and path.endswith("Z")


def test_measuring_serif_with_no_system_fonts(monkeypatch):
    load = text.ImageFont.truetype
    monkeypatch.setattr(text.shutil, "which", lambda name: None)

    def bundled_only(path, *args, **kwargs):
        if Path(path).parent == text.FONT_DIR:
            return load(path, *args, **kwargs)
        raise OSError("no system fonts")

    monkeypatch.setattr(text.ImageFont, "truetype", bundled_only)
    font = text.serif_font.__wrapped__(True, True)
    assert font.getname()[0] == "Inter"
    assert font.getlength("Title") > 0


@pytest.mark.parametrize("ext", ["svg", "pdf"])
def test_saving_closes_the_font_files(ext, tmp_path):
    render._cut.cache_clear()  # cached cuts and instances read no file, so this save makes its own
    render._static.cache_clear()
    gc.collect()  # earlier tests' leftovers are freed before recording starts
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", ResourceWarning)
        vl.bars({"A": 1, "B": 2}, title="t").save(tmp_path / f"f.{ext}")
        gc.collect()  # an unclosed font sits in a reference cycle, so it is freed (and warns) only when collected
    assert render._cut.cache_info().misses  # the save read a font file
    unclosed = [str(w.message) for w in caught if issubclass(w.category, ResourceWarning) and ".ttf" in str(w.message)]
    assert not unclosed

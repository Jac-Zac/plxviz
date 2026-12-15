"""The palette as data (viz.web): docs/palette.json stays current, and exports default to light."""
from __future__ import annotations

import json
from pathlib import Path

import viz as vl
from viz import theme as th
from viz import web
from viz.cli import main

COPY = Path(__file__).resolve().parents[1] / "docs" / "palette.json"


def test_the_committed_copy_is_current():
    assert json.loads(COPY.read_text()) == web.palette(), (
        "docs/palette.json is out of date: run `viz colors --json > docs/palette.json`")


def test_the_cli_prints_the_same_data(capsys):
    assert main(["colors", "--json"]) == 0
    assert json.loads(capsys.readouterr().out) == web.palette()


def test_dark_cli_export_keeps_the_default_export_light(capsys):
    light = web.palette()
    try:
        assert main(["--theme", "dark", "colors", "--json"]) == 0
        data = json.loads(capsys.readouterr().out)
        assert data["theme"] == th.THEME == "dark"
        assert [data["colors"][k] for k in data["vibrant"]] == [th.color(k) for k in vl.PALETTES["vibrant"]]
        assert web.palette() == light
        assert th.THEME == "dark"  # and the theme in effect is left alone
    finally:
        vl.set_defaults(theme="light")


def test_roles_and_series_name_colors_in_the_palette():
    p = web.palette()
    for name in (*p["roles"].values(), *p["series"], *p["muted"], *p["ordered"], *p["outcomes"].values()):
        assert name in p["colors"], name
    assert p["colors"][p["roles"]["intervention"]] == "#A37F1F"


def test_reference_values_match_the_formulas():
    ref = web.palette()["reference"]
    assert ref["tone"]["gold"][-1] == [1.0, th.tone("gold", 1.0)]
    assert ref["ramp"]["3"] == th.ramp(3)
    assert ref["text-on"]["navy"] == th.text_on(th.PALETTE["navy"])

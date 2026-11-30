"""Test all module."""

import json
import os
from importlib import resources
from pathlib import Path
from typing import NamedTuple

import matplotlib
import matplotlib.pyplot as plt
import pytest
from matplotlib.colors import LinearSegmentedColormap, ListedColormap, to_rgba

import tol_colors as tc

with resources.files("tol_colors").joinpath("colors.json").open("r") as fp:
    _colors = json.load(fp)


class TestColorsets:
    csets_type = dict(
        bright=tc.Bright,
        vibrant=tc.Vibrant,
        muted=tc.Muted,
        high_contrast=tc.HighContrast,
        medium_contrast=tc.MediumContrast,
        pale=tc.Pale,
        dark=tc.Dark,
        light=tc.Light,
        land_cover=tc.LandCover,
    )

    def test_attributes(self):
        for name, t in self.csets_type.items():
            assert isinstance(getattr(tc, name), t)

    def test_mapping(self):
        assert len(tc.colorsets) == len(self.csets_type)

        for name, t in self.csets_type.items():
            assert isinstance(tc.colorsets[name], t)

        # test hyphens management
        assert tc.colorsets["high_contrast"] == tc.colorsets["high-contrast"]
        assert tc.colorsets["medium_contrast"] == tc.colorsets["medium-contrast"]
        assert tc.colorsets["land_cover"] == tc.colorsets["land-cover"]

    def test_values(self):
        # only test some of the values
        assert tc.bright.blue == "#4477AA"
        assert tc.vibrant.magenta == "#EE3377"
        assert tc.muted.sand == "#DDCC77"
        assert tc.high_contrast.yellow == "#DDAA33"
        assert tc.medium_contrast.light_red == "#EE99AA"
        assert tc.pale.pale_red == "#FFCCCC"
        assert tc.light.pink == "#FFAABB"
        assert tc.dark.dark_green == "#225522"
        assert tc.land_cover.mixed_forest == "#55AA22"

    def test_all_values(self):
        for name in self.csets_type:
            cset = tc.colorsets[name]
            for colorname in cset._fields:
                assert getattr(cset, colorname) == _colors["colorsets"][name][colorname]


class TestSetDefault:
    def check_cycler(self, fname: Path | str, cset: NamedTuple) -> None:
        rcparams = matplotlib.rc_params_from_file(
            str(fname), use_default_template=False
        )
        cycler = rcparams.get("axes.prop_cycle")

        assert cycler is not None
        assert cycler.keys == {"color"}
        assert tuple(cycler.by_key()["color"]) == cset

    def config_line(self, cset: str):
        colors = [c[1:] for c in tc.colorsets[cset]]
        line = f"axes.prop_cycle : cycler(color={colors!s})"
        return line

    def test_dry(self, tmp_path: Path) -> None:
        fname = tmp_path / "matplotlibrc"
        tc.set_default_colors("bright", fname=str(fname), dry=True)
        assert not os.path.exists(fname)

        # existing file
        tc.set_default_colors("vibrant", fname=str(fname))
        with open(fname) as fp:
            content = fp.read()
        tc.set_default_colors("bright", fname=str(fname), dry=True)
        with open(fname) as fp:
            new_content = fp.read()
        assert new_content == content

    def test_print_output(self, capfd, tmp_path: Path) -> None:
        fname = tmp_path / "matplotlibrc"

        lines = [
            f"New config line: {self.config_line('bright')}",
            f"Injecting line in file '{fname!s}'",
        ]

        tc.set_default_colors("bright", fname=str(fname))
        captured = capfd.readouterr()
        assert captured.out.splitlines() == lines

        lines = [
            f"New config line: {self.config_line('vibrant')}",
            f"Injecting line in file '{fname!s}'",
            f"Replacing existing line 0:'{self.config_line('bright')}'",
        ]
        tc.set_default_colors("vibrant", fname=str(fname))
        captured = capfd.readouterr()
        assert captured.out.splitlines() == lines

    def test_new_file(self, tmp_path: Path) -> None:
        fname = tmp_path / "matplotlibrc"
        tc.set_default_colors("bright", fname=str(fname))

        with open(fname) as fd:
            lines = fd.readlines()
            assert len(lines) == 1
            assert lines[0].strip() == self.config_line("bright")

    def test_existing_file(self, tmp_path: Path) -> None:
        fname = tmp_path / "matplotlibrc"
        tc.set_default_colors("bright", fname=str(fname))
        tc.set_default_colors("vibrant", fname=str(fname))

        with open(fname) as fd:
            lines = fd.readlines()
            assert len(lines) == 1
            assert lines[0].strip() == self.config_line("vibrant")

        self.check_cycler(fname, tc.vibrant)

    def test_existing_file_multiline(self, tmp_path: Path) -> None:
        fname = tmp_path / "matplotlibrc"
        lines = [
            "font.size : 9\n",
            "\n",
            self.config_line("bright") + "\n",
            "\n",
            "figure.dpi : 150\n",
        ]
        with open(fname, "w") as fd:
            fd.writelines(lines)

        tc.set_default_colors("vibrant", fname=str(fname))
        lines[2] = self.config_line("vibrant") + "\n"
        with open(fname) as fd:
            assert fd.readlines() == lines

        self.check_cycler(fname, tc.vibrant)

    def test_existing_complex_cycler(self, tmp_path: Path) -> None:
        fname = tmp_path / "matplotlibrc"
        lines = [
            "font.size : 9\n",
            "axes.prop_cycle : cycler(color=['r', 'g'], linestyle=['-', '--'])\n",
        ]
        with open(fname, "w") as fd:
            fd.writelines(lines)

        with pytest.raises(RuntimeError):
            tc.set_default_colors("vibrant", fname=str(fname))


class TestColormaps:
    cmaps_discrete = ["sunset", "nightfall", "BuRd", "PRGn", "YlOrBr", "WhOrBr"]
    cmaps_linear = [
        "iridescent",
        "incandescent",
        "rainbow",
        "rainbow_WhBr",
        "rainbow_WhRd",
        "rainbow_PuRd",
        "rainbow_PuBr",
    ]

    def get_linear(self):
        yield from self.cmaps_discrete + self.cmaps_linear
        yield from [f"{name}_r" for name in self.cmaps_discrete + self.cmaps_linear]

    def get_discrete(self):
        discrete = [f"{name}_discrete" for name in self.cmaps_discrete]
        yield from discrete
        yield from [f"{name}_r" for name in discrete]

    def get_all(self):
        yield from self.get_linear()
        yield from self.get_discrete()

    def test_attributes(self):
        for name in self.get_all():
            assert hasattr(tc, name)

    def test_mapping(self):
        for name in self.get_all():
            assert name in tc.colormaps

        all_names = list(self.get_all())
        assert len(all_names) == len(tc.colormaps)

    def test_copy(self):
        for name in self.get_all():
            assert tc.colormaps[name] is not getattr(tc, name)

    def test_bad(self):
        for name in self.get_all():
            if name.startswith("rainbow"):
                if name.startswith("rainbow_Pu"):
                    bad = _colors["rainbow_linear"]["bad_Pu"]
                else:
                    bad = _colors["rainbow_linear"]["bad_Wh"]
            else:
                name_data = name.removesuffix("_r").removesuffix("_discrete")
                bad = _colors["colormaps"][name_data]["bad"]
            cmap = tc.colormaps[name]
            assert all(cmap.get_bad() == to_rgba(bad))

    def test_types(self):
        for name in self.get_linear():
            assert isinstance(tc.colormaps[name], LinearSegmentedColormap)
            assert isinstance(getattr(tc, name), LinearSegmentedColormap)
        for name in self.get_discrete():
            assert isinstance(tc.colormaps[name], ListedColormap)
            assert isinstance(getattr(tc, name), ListedColormap)

    def test_registered(self):
        for name in self.get_all():
            assert f"tol.{name}" in plt.colormaps

    def test_discrete_rainbow(self):
        for i in range(1, 24):
            cmap = tc.rainbow_discrete(i)
            assert isinstance(cmap, ListedColormap)
            assert cmap.N == i

        for i in [0, 25]:
            with pytest.raises(ValueError):
                tc.rainbow_discrete(i)

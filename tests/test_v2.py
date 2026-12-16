"""Tests for v2/run.py on made-up data (the JMD files are not needed)."""

import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "v2"))

import run  # noqa: E402

AGES = list(range(0, 90))
YEARS = list(range(run.YEARS[0], run.YEARS[1] + 1))


def write_jmd(folder, name, values):
    """A file in the JMD 1x1 layout: two header lines, column names, then Year Age Female Male Total."""
    lines = ["Japan, made up", "", "Year Age Female Male Total"]
    for (y, a), (f, m) in values.items():
        lines.append(f"{y} {a} {f} {m} {f + m}")
    (folder / name).write_text("\n".join(lines) + "\n")


def smooth_tables(rate_of_age):
    """Deaths = rate x exposure with exposure 1000 everywhere, the same rate curve every year and both sexes."""
    exp = {(y, a): (1000.0, 1000.0) for y in YEARS for a in AGES}
    dea = {(y, a): (1000.0 * rate_of_age(a), 1000.0 * rate_of_age(a)) for y in YEARS for a in AGES}
    return dea, exp


def test_touched_ages_of_mens_42():
    """Kazoedoshi 42 touches Western 39 to 42 (mae-yaku 41 and ato-yaku 43 spread over two ages each)."""
    t = run.touched("male")
    assert {39, 40, 41, 42} <= t
    assert 38 not in t and 43 not in t


def test_ratio_is_one_when_log_rate_is_quadratic(tmp_path):
    """With a log death rate exactly quadratic in age and no yakudoshi effect, every yearly ratio is 1."""
    dea, exp = smooth_tables(lambda a: np.exp(-9 + 0.08 * a + 0.0004 * a * a))
    write_jmd(tmp_path, "Deaths_1x1.txt", dea)
    write_jmd(tmp_path, "Exposures_1x1.txt", exp)
    years, ages, tab = run.load(tmp_path)
    for s in run.SEXES:
        for K in run.KAZOE[s]:
            q, fit, _ = run.main_ratio(tab, ages, s, K, run.touched(s))
            assert len(fit) == run.MIN_AGES
            assert np.allclose(q, 1.0, atol=1e-9)


def test_ratio_shows_an_added_effect(tmp_path):
    """A 10% higher death rate at the two ages of men's 42 gives a median ratio of 1.10."""
    rate = lambda a: np.exp(-9 + 0.08 * a)  # noqa: E731
    dea, exp = smooth_tables(rate)
    for y in YEARS:
        for a in (40, 41):
            dea[(y, a)] = (dea[(y, a)][0], 1.1 * dea[(y, a)][1])
    write_jmd(tmp_path, "Deaths_1x1.txt", dea)
    write_jmd(tmp_path, "Exposures_1x1.txt", exp)
    years, ages, tab = run.load(tmp_path)
    q, _, _ = run.main_ratio(tab, ages, "male", 42, run.touched("male"))
    assert np.median(q) == pytest.approx(1.1, abs=1e-9)


def test_load_stops_when_rows_differ(tmp_path):
    dea, exp = smooth_tables(lambda a: 0.01)
    del exp[(1985, 41)]
    write_jmd(tmp_path, "Deaths_1x1.txt", dea)
    write_jmd(tmp_path, "Exposures_1x1.txt", exp)
    with pytest.raises(SystemExit):
        run.load(tmp_path)

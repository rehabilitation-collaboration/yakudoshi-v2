"""Yakudoshi and mortality, replacement version: every number of the paper comes from this script.

Design: preprint-audit-2026-12/redo/yakudoshi/DESIGN.md (first half, blessed 2026-12-16). The measures are the ones
the 2026-12 audit already ran (b_kazoe.py sections 4 and 5, c_null.py section 3, c_null2.py section 5), so the
results were seen before this script was written.

Usage: python -I v2/run.py --data <folder with Deaths_1x1.txt and Exposures_1x1.txt> [--out v2/results]
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy import stats

KAZOE = {"male": [25, 42, 61], "female": [19, 33, 37, 61]}
SEXES = ("male", "female")
YEARS = (1947, 2024)
SETTINGS = ((4.5, 2), (6.5, 2), (8.5, 3))  # half-width of the age window around the pair, degree of the curve
MIN_AGES = 6
PLACEBO_A = range(20, 78)  # the pair (a-1, a), as in the audit
BOOT = {"L": 5, "B": 4000, "seed": 1}
FIRST_K = 3  # first version: mean of the ages within +-3
YOUNG = range(13, 25)  # women, single ages shown around kazoe 19


def parse(path):
    """JMD 1x1 file -> {(year, age): {"female": v, "male": v}}; '.' is missing, '110+' is 110."""
    out = {}
    for line in Path(path).read_text().splitlines()[3:]:
        p = line.split()
        if len(p) != 5:
            continue
        key = (int(p[0]), 110 if p[1] == "110+" else int(p[1]))
        if key in out:
            raise SystemExit("duplicate row %s in %s" % (key, path))
        out[key] = {"female": float("nan") if p[2] == "." else float(p[2]),
                    "male": float("nan") if p[3] == "." else float(p[3])}
    return out


def load(folder):
    """Deaths and exposures joined on (year, age); stops if the keys differ."""
    d, e = parse(Path(folder) / "Deaths_1x1.txt"), parse(Path(folder) / "Exposures_1x1.txt")
    if set(d) != set(e):
        raise SystemExit("deaths and exposures do not have the same (year, age) rows")
    years = sorted({y for y, _ in d})
    if (years[0], years[-1], len(years)) != (YEARS[0], YEARS[1], YEARS[1] - YEARS[0] + 1):
        raise SystemExit("years are %s-%s (%d)" % (years[0], years[-1], len(years)))
    ages = sorted({a for _, a in d})
    tab = {}
    for s in SEXES:
        D = np.array([[d[(y, a)][s] for a in ages] for y in years])
        E = np.array([[e[(y, a)][s] for a in ages] for y in years])
        with np.errstate(divide="ignore", invalid="ignore"):
            tab[s] = {"deaths": D, "exposure": E, "rate": D / E}
    return years, ages, tab


def col(tab, ages, s, what, age_list):
    return tab[s][what][:, [ages.index(a) for a in age_list]]


def touched(s):
    """Western ages that hold yakudoshi, mae-yaku or ato-yaku people: K-3..K for every kazoe K."""
    return {K + j - i for K in KAZOE[s] for j in (-1, 0, 1) for i in (1, 2)}


def window(center, k, skip):
    return [x for x in range(int(center - k + .5), int(center + k + .5) + 1) if x not in skip]


def pair_ratio(tab, ages, s, K, k, deg, skip):
    """Yearly ratio: geometric mean of the rates at Western K-2 and K-1 over the curve fitted (log rate, polynomial
    of degree deg, separately in each year) to the ages in the window that are not in skip. None if fewer than 6."""
    c = K - 1.5
    fit = window(c, k, skip)
    if len(fit) < MIN_AGES:
        return None, fit
    h = np.linalg.pinv(np.vander(np.array(fit) - c, deg + 1, increasing=True))
    at = np.vander([-.5, .5], deg + 1, increasing=True).mean(0) @ h
    lr = np.log(col(tab, ages, s, "rate", [K - 2, K - 1])).mean(1)
    q = np.exp(lr - np.log(col(tab, ages, s, "rate", fit)) @ at)
    if not np.all(np.isfinite(q)):
        raise SystemExit("not finite: %s kazoe %d" % (s, K))
    return q, fit


def main_ratio(tab, ages, s, K, skip):
    """The main measure: the narrowest setting of SETTINGS with degree 2 that gives at least 6 ages."""
    for k, deg in SETTINGS[:2]:
        q, fit = pair_ratio(tab, ages, s, K, k, deg, skip)
        if q is not None:
            return q, fit, (k, deg)
    return None, fit, None


def block_ci(x):
    """Circular moving-block bootstrap of the median over years (block 5, 4,000 draws, seed 1)."""
    rng, n = np.random.default_rng(BOOT["seed"]), len(x)
    st = rng.integers(0, n, (BOOT["B"], int(np.ceil(n / BOOT["L"]))))
    idx = ((st[:, :, None] + np.arange(BOOT["L"])) % n).reshape(BOOT["B"], -1)[:, :n]
    return [float(v) for v in np.percentile(np.median(x[idx], axis=1), [2.5, 97.5])]


def placebo(tab, ages, rule):
    """The same measure at pairs (a-1, a) that hold no yakudoshi people. rule 'same': exactly the main measure with
    the pair as K-2, K-1 (its own K-3..K left out of the curve). rule 'audit': the audit's check (degree 2, ages
    a-7..a+6 without a-3..a+1), kept only to compare with the audit."""
    out = []
    for s in SEXES:
        tc = touched(s)
        for a in PLACEBO_A:
            if a in tc or a - 1 in tc:
                continue
            if rule == "same":
                q, fit, st = main_ratio(tab, ages, s, a + 1, tc | set(range(a - 2, a + 2)))
                if q is None:
                    continue
            else:
                fit = [x for x in range(a - 7, a + 7) if x not in tc and not a - 3 <= x <= a + 1]
                if len(fit) < MIN_AGES:
                    continue
                x = np.array(fit) - (a - .5)
                at = np.vander([-.5, .5], 3, increasing=True).mean(0) @ np.linalg.pinv(np.vander(x, 3, increasing=True))
                q = np.exp(np.log(col(tab, ages, s, "rate", [a - 1, a])).mean(1) - np.log(col(tab, ages, s, "rate", fit)) @ at)
            out.append({"sex": s, "ages": [a - 1, a], "median": float(np.median(q)), "fit_ages": fit})
    return out


def first_version(tab, ages, s, a):
    """The first version's ratio: the rate at a over the mean rate of the ages within +-3 (a itself left out)."""
    nb = [a + i for i in range(-FIRST_K, FIRST_K + 1) if i]
    return col(tab, ages, s, "rate", [a])[:, 0] / col(tab, ages, s, "rate", nb).mean(1)


def single_n2(tab, ages, s, a):
    """One Western age over a quadratic (log rate) through the six ages within +-3 (audit's N2)."""
    nb = [a + i for i in (-3, -2, -1, 1, 2, 3)]
    h = np.linalg.pinv(np.vander(np.array(nb, float) - a, 3, increasing=True))[0]
    return col(tab, ages, s, "rate", [a])[:, 0] / np.exp(np.log(col(tab, ages, s, "rate", nb)) @ h)


def yakudoshi_rows(tab, ages, years, pl_same):
    rows = []
    pmed = np.array([p["median"] for p in pl_same])
    for s in SEXES:
        tc = touched(s)
        for K in KAZOE[s]:
            q, fit, st = main_ratio(tab, ages, s, K, tc)
            if q is None:
                raise SystemExit("no window with %d ages: %s kazoe %d" % (MIN_AGES, s, K))
            lo, hi = block_ci(q)
            m = float(np.median(q))
            curves = []
            for k, deg in SETTINGS:
                qq, ff = pair_ratio(tab, ages, s, K, k, deg, tc)
                if qq is not None:
                    curves.append({"half_width": k, "degree": deg, "ages": ff, "median": float(np.median(qq))})
            inside = PLACEBO_A.start - 1 <= K - 2 and K - 1 <= PLACEBO_A.stop - 1
            fv = first_version(tab, ages, s, K - 1)
            rows.append({
                "sex": s, "kazoe": K, "western": [K - 2, K - 1], "fit_ages": fit, "setting": list(st),
                "median": m, "ci95": [lo, hi], "max_increase_pct": 100 * (hi - 1),
                "share_placebo_as_high": float((pmed >= m).mean()) if inside else None,
                "inside_placebo_range": inside,
                "curve_settings": curves,
                "curve_range": [min(c["median"] for c in curves), max(c["median"] for c in curves)],
                "deaths_pair": float(np.nansum(col(tab, ages, s, "deaths", [K - 2, K - 1]))),
                "deaths_curve_ages": float(np.nansum(col(tab, ages, s, "deaths", fit))),
                "first_version": {"western": K - 1, "median": float(np.median(fv)),
                                  "wilcoxon_p": float(stats.wilcoxon(fv - 1).pvalue)},
                "years": len(q), "yearly": [float(v) for v in q],
            })
    return rows


def first_version_at_other_ages(tab, ages):
    """The first version's test (ratio against 1.0, Wilcoxon) at every age 15..80 that is not a yakudoshi, mae- or
    ato-yaku age as the first version defined them (kazoe-1 and +-1)."""
    res = []
    for s in SEXES:
        yaku = {K - 1 + j for K in KAZOE[s] for j in (-1, 0, 1)}
        for a in range(15, 81):
            if a in yaku:
                continue
            fv = first_version(tab, ages, s, a)
            res.append({"sex": s, "age": a, "median": float(np.median(fv)), "p": float(stats.wilcoxon(fv - 1).pvalue)})
    n = len(res)
    sig = sum(r["p"] < .05 for r in res)
    return {"ages": n, "p_below_05": sig, "share": sig / n,
            "lower_and_p_below_05": sum(r["p"] < .05 and r["median"] < 1 for r in res), "rows": res}


def summary_placebo(pl):
    m = np.array([p["median"] for p in pl])
    return {"pairs": len(pl), "median": float(np.median(m)), "p5": float(np.percentile(m, 5)),
            "p95": float(np.percentile(m, 95)), "min": float(m.min()), "max": float(m.max())}


def write_csv(path, rows, keys):
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(keys)
        for r in rows:
            w.writerow([r[k] for k in keys])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", default=str(Path(__file__).parent / "results"))
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    years, ages, tab = load(a.data)
    pl_same, pl_audit = placebo(tab, ages, "same"), placebo(tab, ages, "audit")
    rows = yakudoshi_rows(tab, ages, years, pl_same)
    young = [{"age": x, "median": float(np.median(single_n2(tab, ages, "female", x)))} for x in YOUNG]
    res = {
        "data": {"files": {n: hashlib.sha256((Path(a.data) / n).read_bytes()).hexdigest()
                           for n in ("Deaths_1x1.txt", "Exposures_1x1.txt")},
                 "years": [years[0], years[-1], len(years)],
                 "deaths_total": {s: float(np.nansum(tab[s]["deaths"])) for s in SEXES}},
        "yakudoshi": rows,
        "placebo": summary_placebo(pl_same),
        "placebo_audit_rule": summary_placebo(pl_audit),
        "first_version_at_other_ages": first_version_at_other_ages(tab, ages),
        "women_single_ages_n2": young,
    }
    (out / "results.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    write_csv(out / "placebo.csv", [dict(p, ages="%d-%d" % tuple(p["ages"])) for p in pl_same], ["sex", "ages", "median"])
    with open(out / "yearly.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["year"] + ["%s_k%d" % (r["sex"], r["kazoe"]) for r in rows])
        for i, y in enumerate(years):
            w.writerow([y] + [r["yearly"][i] for r in rows])
    print("written", out)


if __name__ == "__main__":
    main()

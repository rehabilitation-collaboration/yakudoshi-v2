"""Tables, figures and the values quoted in the text, from the outputs of v2/run.py (no new analysis).

Usage: python -I v2/report.py --data <folder with Deaths_1x1.txt and Exposures_1x1.txt>
Writes v2/results/summary.json, table1.md, table2.md, figure1.png.
"""
import argparse
import csv
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run  # noqa: E402

OUT = HERE / "results"
SEX = {"male": "Men", "female": "Women"}
BLUE, GREY, INK = "#257de0", "#888888", "#222222"
YOUNG_PAIRS = range(20, 23)  # women's pairs (20,21), (21,22), (22,23): the neighbours of kazoe 19 in the reference
ADULT = 40  # reference pairs whose younger age is 40 or more
YOUNGEST = {("male", 25), ("female", 19)}  # the two youngest yakudoshi


def p_text(p):
    return "<0.001" if p < 0.001 else f"{p:.3f}"


def missing_cells(folder):
    """Cells of the death rate that are missing (exposure zero or '.'), by sex."""
    years, ages, tab = run.load(folder)
    out = {}
    for s in run.SEXES:
        bad = ~np.isfinite(tab[s]["rate"])
        yi, ai = np.nonzero(bad)
        out[s] = {"cells": int(bad.sum()), "min_age": int(min(ages[i] for i in ai)), "last_year": int(max(years[i] for i in yi))}
    return out


def summary(res, placebo, folder):
    yk = {(y["sex"], y["kazoe"]): y for y in res["yakudoshi"]}
    six = [y for y in res["yakudoshi"] if (y["sex"], y["kazoe"]) != ("female", 19)]
    f19 = yk[("female", 19)]
    young = [p["median"] for p in placebo if p["sex"] == "female" and p["lo"] in YOUNG_PAIRS]
    fv = res["first_version_at_other_ages"]
    single = [w["median"] for w in res["women_single_ages_n2"]]
    tot = res["data"]["deaths_total"]
    pairs_deaths = sum(y["deaths_pair"] for y in res["yakudoshi"])
    yrs = res["data"]["years"]
    return {
        "year_first": yrs[0], "year_last": yrs[1], "years_n": yrs[2],
        "deaths_male": tot["male"], "deaths_female": tot["female"],
        "f19_median": f19["median"], "f19_lo": f19["ci95"][0], "f19_hi": f19["ci95"][1],
        "deaths_all": tot["male"] + tot["female"],
        "deaths_pairs": pairs_deaths,
        "deaths_pairs_pct": 100 * pairs_deaths / (tot["male"] + tot["female"]),
        "missing": missing_cells(folder),
        "six_min": min(y["median"] for y in six), "six_max": max(y["median"] for y in six),
        "six_lo_min": min(y["ci95"][0] for y in six), "six_hi_max": max(y["ci95"][1] for y in six),
        "f19_curve_min": f19["curve_range"][0], "f19_curve_max": f19["curve_range"][1],
        "young_pairs_min": min(young), "young_pairs_max": max(young),
        "m25_curve_min": yk[("male", 25)]["curve_range"][0], "m25_curve_max": yk[("male", 25)]["curve_range"][1],
        "single_min": min(single), "single_max": max(single),
        "fv_pct": 100 * fv["share"],
        "pairs_n": res["placebo"]["pairs"], "pairs_audit_n": res["placebo_audit_rule"]["pairs"],
        "pairs_adult_min": min(p["median"] for p in placebo if p["lo"] >= ADULT),
        "pairs_adult_max": max(p["median"] for p in placebo if p["lo"] >= ADULT),
        "seven_min": min(y["median"] for y in res["yakudoshi"]),
        "seven_max": max(y["median"] for y in res["yakudoshi"]),
        "seven_curve_min": min(y["curve_range"][0] for y in res["yakudoshi"]),
        "seven_curve_max": max(y["curve_range"][1] for y in res["yakudoshi"]),
        **curve_ranges_split(res),
        "deaths_pairs_million": pairs_deaths / 1e6,
        "pairs_dropped": len(reference_candidates() - {(p["sex"], p["lo"]) for p in placebo}),
        **pairs_near_women_33_37(yk, placebo),
        **first_version_spread(res),
    }


def reference_candidates():
    """(sex, younger age) of every pair (a-1, a) that holds no yakudoshi people, before the six-age rule of run.py."""
    return {(s, a - 1) for s in run.SEXES for a in run.PLACEBO_A
            if a not in run.touched(s) and a - 1 not in run.touched(s)}


def curve_ranges_split(res):
    """Range over the curve choices at men's 25 and women's 19 (the youngest two) and at the other five."""
    young = [y for y in res["yakudoshi"] if (y["sex"], y["kazoe"]) in YOUNGEST]
    other = [y for y in res["yakudoshi"] if (y["sex"], y["kazoe"]) not in YOUNGEST]
    return {"five_curve_min": min(y["curve_range"][0] for y in other), "five_curve_max": max(y["curve_range"][1] for y in other),
            "young2_curve_min": min(y["curve_range"][0] for y in young), "young2_curve_max": max(y["curve_range"][1] for y in young)}


def pairs_near_women_33_37(yk, placebo):
    """Younger age of the women's reference pairs nearest below women's 33 and nearest above women's 37."""
    lo = [p["lo"] for p in placebo if p["sex"] == "female"]
    return {"near_f33_37_below": max(a for a in lo if a < yk[("female", 33)]["western"][0]),
            "near_f33_37_above": min(a for a in lo if a > yk[("female", 37)]["western"][1])}


def first_version_spread(res):
    """The first version's ratios: at the 111 other ages, and at the yakudoshi where it found P < 0.05 below 1.0."""
    rows = res["first_version_at_other_ages"]["rows"]
    above = [r["age"] for r in rows if r["p"] < .05 and r["median"] > 1]
    low = [y["first_version"]["median"] for y in res["yakudoshi"]
           if y["first_version"]["wilcoxon_p"] < .05 and y["first_version"]["median"] < 1]
    return {"fv_median_other": float(np.median([r["median"] for r in rows])),
            "fv_ages_male": sum(r["sex"] == "male" for r in rows), "fv_ages_female": sum(r["sex"] == "female" for r in rows),
            "fv_above_n": len(above), "fv_above_age_min": min(above), "fv_above_age_max": max(above),
            "fv_yaku_low_n": len(low), "fv_yaku_low_min": min(low), "fv_yaku_low_max": max(low)}


def table1(res):
    rows = ["| Sex | Yakudoshi (kazoedoshi) | Western ages | Ages used for the curve | Deaths at the two ages | Deaths at the curve ages |",
            "|---|---|---|---|---|---|"]
    for y in res["yakudoshi"]:
        rows.append(f"| {SEX[y['sex']]} | {y['kazoe']} | {y['western'][0]} and {y['western'][1]} | "
                    f"{', '.join(str(a) for a in y['fit_ages'])} | {y['deaths_pair']:,.0f} | {y['deaths_curve_ages']:,.0f} |")
    return "\n".join(rows) + "\n"


def table2(res):
    rows = ["| Sex | Yakudoshi (kazoedoshi) | First version: ratio at one age (age) | First version: P | This version: median ratio (95% interval) | Range over curve choices |",
            "|---|---|---|---|---|---|"]
    for y in res["yakudoshi"]:
        f = y["first_version"]
        rows.append(f"| {SEX[y['sex']]} | {y['kazoe']} | {f['median']:.3f} ({f['western']}) | {p_text(f['wilcoxon_p'])} | "
                    f"{y['median']:.3f} ({y['ci95'][0]:.3f} to {y['ci95'][1]:.3f}) | "
                    f"{y['curve_range'][0]:.3f} to {y['curve_range'][1]:.3f} |")
    return "\n".join(rows) + "\n"


def style(ax):
    ax.axhline(1.0, color=INK, lw=0.8, zorder=1)
    ax.grid(axis="y", color="#e6e6e6", lw=0.6, zorder=0)
    for k in ("top", "right"):
        ax.spines[k].set_visible(False)
    ax.tick_params(labelsize=8, colors=INK)


def figure1(res, placebo, path):
    fig, axes = plt.subplots(1, 2, figsize=(6.3, 3.2), sharey=True)
    for ax, s in zip(axes, run.SEXES):
        style(ax)
        pl = [p for p in placebo if p["sex"] == s]
        ax.scatter([p["lo"] for p in pl], [p["median"] for p in pl], s=14, color=GREY, zorder=2,
                   label="Pairs of ages without yakudoshi people")
        for y in res["yakudoshi"]:
            if y["sex"] != s:
                continue
            x, m, (lo, hi) = y["western"][0], y["median"], y["ci95"]
            outside = not y["inside_placebo_range"]
            ax.errorbar([x], [m], yerr=[[m - lo], [hi - m]], fmt="o", ms=6, color=BLUE, mfc="white" if outside else BLUE,
                        mew=1.5, elinewidth=1.5, capsize=0, zorder=3)
            ax.annotate(str(y["kazoe"]), (x, hi), textcoords="offset points", xytext=(0, 4), ha="center", fontsize=8, color=INK)
        ax.set_title(SEX[s], fontsize=9, color=INK)
        ax.set_xlabel("Younger of the two Western ages", fontsize=8, color=INK)
    axes[0].set_ylabel("Ratio to the expected death rate", fontsize=8, color=INK)
    h = [plt.Line2D([], [], marker="o", ls="", color=BLUE, ms=6, label="Yakudoshi (median, 95% interval)"),
         plt.Line2D([], [], marker="o", ls="", color=BLUE, mfc="white", mew=1.5, ms=6, label="Women's 19 (no pairs at its ages)"),
         plt.Line2D([], [], marker="o", ls="", color=GREY, ms=4, label="Pairs without yakudoshi, mae- or ato-yaku people")]
    fig.legend(handles=h, loc="lower center", ncol=2, fontsize=7, frameon=False)
    fig.tight_layout(rect=(0, 0.11, 1, 1))
    fig.savefig(path, dpi=200)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    a = ap.parse_args()
    res = json.loads((OUT / "results.json").read_text())
    placebo = [dict(sex=r["sex"], lo=int(r["ages"].split("-")[0]), median=float(r["median"]))
               for r in csv.DictReader(open(OUT / "placebo.csv"))]
    (OUT / "summary.json").write_text(json.dumps(summary(res, placebo, a.data), indent=1))
    (OUT / "table1.md").write_text(table1(res))
    (OUT / "table2.md").write_text(table2(res))
    figure1(res, placebo, OUT / "figure1.png")
    print("written", OUT)


if __name__ == "__main__":
    main()

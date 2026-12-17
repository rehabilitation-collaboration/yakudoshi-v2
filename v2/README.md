# v2: reanalysis after the retraction

The paper posted on SSRN on 16 April 2026 (abstract 6468500) is retracted; the reasons are in
`retracted/notice-of-retraction.pdf`. This folder holds the reanalysis that corrected two of its errors
(the comparison against 1.0 and the placement of each yakudoshi age at one Western age). The
reanalysis could not show whether mortality differs at yakudoshi ages, and no new paper was made from it.
Besides `v2/`, the files added for the retraction are `README.md`, `CORRECTIONS.md`, `retracted/` and
`tests/test_v2.py`; the other files are the first version's, kept unchanged for the record. Every item the
December 2026 audit asked to fix is listed in `CORRECTIONS.md` at the top of the repository.

## Data

The analysis reads two files of the Japanese Mortality Database (JMD), National Institute of Population
and Social Security Research (https://www.ipss.go.jp/p-toukei/JMD/index-en.asp), version 005_002
(last modified 20 February 2026), downloaded on 18 March 2026: `Deaths_1x1.txt` (deaths) and
`Exposures_1x1.txt` (exposures in person-years), for Japan by sex, single year of age and calendar year,
1947 to 2024. The files are not redistributed here. Their SHA-256 fingerprints are written by `run.py`
into `results/results.json` (`data.files`):

- `Deaths_1x1.txt` 070320b406e0e89e8b8fa81bfc7456eaaa9321d70c4d534bf66dd0ff6ecb6aab
- `Exposures_1x1.txt` 7139a45f612dbfc3e814667ef450650407b372fffa2fbd2760ad3506f4b0287f

Download them from the JMD site (the version above is under its previous versions) into one folder.

## Run

From the repository root, with Python 3.14.3 and the packages in `v2/requirements.txt`
(the versions that ran this analysis):

```
python -I -m pytest tests/test_v2.py \
  && python -I v2/run.py --data <folder with the two files> \
  && python -I v2/report.py --data <folder with the two files> \
  && python -I retracted/build.py
```

The commands are joined with `&&`, so each runs only if the one before it succeeded. Run separately,
a failed `run.py` or `report.py` leaves the earlier outputs in `results/`, and `retracted/build.py` would
make the notice from them.

`run.py` (a few seconds) writes `results/results.json`, the yearly ratios of the seven yakudoshi in
`yearly.csv` and the median ratio of every reference pair in `placebo.csv`. `report.py` makes
`summary.json`, `table1.md`, `table2.md` and `figure1.png`. `retracted/build.py` writes the notice of
retraction with its two numbers taken from `results.json`; no number is typed into the notice by hand.

## What the analysis does

- Deaths and exposures are joined on sex, year and age; the run stops if the two files do not have the
  same rows or the years are not 1947 to 2024.
- A person in kazoedoshi K during a calendar year is Western age K - 2 before the birthday and K - 1
  after it. Each yakudoshi year is the two Western ages K - 2 and K - 1 together (geometric mean of
  their death rates). These ages also hold people in their mae-yaku and ato-yaku years.
- Expected rate: in each year, a quadratic curve in age is fitted by least squares to the log death rates
  at the ages within 4.5 of the pair's centre that hold no yakudoshi, mae-yaku or ato-yaku people
  (Western ages K - 3 to K of every yakudoshi are left out); these are three ages on each side. When
  fewer than six are left, all such ages within 6.5 are used, and they lie mostly on one side (women's
  33 and 37, and reference pairs near yakudoshi ages).
- The yearly ratio is the observed over the expected geometric mean. The median of the 78 yearly ratios
  is given with a 95% interval from a circular moving-block bootstrap (blocks of 5 years, 4,000 draws,
  seed 1).
- Curve choices: the same with a window of 6.5 and a quadratic, and with 8.5 and a cubic, where at least
  six ages are left.
- Reference pairs: the same measure at every pair of adjacent ages from 19 to 77 that holds no
  yakudoshi, mae-yaku or ato-yaku people; pairs with fewer than six ages left even in the wider window
  are left out (82 pairs remain). `results.json` also keeps a summary, not the single pairs, under the
  rule of the December 2026 audit (`placebo_audit_rule`, 65 pairs).
- The first version's comparison (rate at one age over the mean rate of the three ages on each side,
  Wilcoxon signed-rank test against 1.0) at every age 15 to 80 that is not a yakudoshi, mae-yaku or
  ato-yaku age in the first version's definition (`first_version_at_other_ages`).
- `results.json` also keeps values the notice does not use: the share of reference pairs with a ratio as
  high or higher, and the increase that the upper end of each interval allows. Neither is a test, and
  the interval does not include the choice of curve.

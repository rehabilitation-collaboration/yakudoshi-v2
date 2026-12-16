# Reasons for the retraction

Pages refer to `first-version-RETRACTED.pdf`; values come from `v2/results/`. The December 2026 audit is the re-check listed in `CORRECTIONS.md`.

## 1. The comparison against 1.0

For each yakudoshi age and sex, the paper divided the death rate at one Western age by the mean rate of the three ages on each side in each of {{summary.years_n|f0}} years, and tested whether these ratios centered on 1.0 (p. 4).  Such a test can hide a rise (section 3), and P < .05 does not single out yakudoshi ages: at the other ages from 15 to 80, leaving out the paper's yakudoshi, mae-yaku and ato-yaku ages, it gives P < .05 at {{first_version_at_other_ages.p_below_05|f0}} of {{first_version_at_other_ages.ages|f0}}. Of these,
{{first_version_at_other_ages.lower_and_p_below_05|f0}} medians are below 1 and {{summary.fv_above_n|f0}} above 1. The paper's own ratios and P values can be recomputed (`v2/results/table2.md`).

## 2. One Western age per yakudoshi age

Yakudoshi ages are counted in kazoedoshi: 1 at birth, plus 1 every 1 January. In a calendar year, kazoedoshi K is
Western age K - 2 before the birthday and K - 1 after it, so, with birthdays spread evenly, about half are at each. The paper used K - 1 (p. 3), and K - 2 in a sensitivity analysis; each puts everyone at one age, and the other age was among the six comparison ages. With K - 2 it found a rise at
men's kazoedoshi 25 (1.020, P = 0.002), called exploratory (p. 7).

## 3. The unreported earlier analysis

An earlier analysis of the same data is at https://github.com/rehabilitation-collaboration/yakudoshi-mortality
(commit c4692b5; lines of its `manuscript.md`). Its primary model, a negative binomial regression with an
age spline (line 64), gave rate ratios that reversed between 3 and 9 degrees of freedom: men 1.042 and 0.966, women
0.962 and 1.024 (line 179). Including the years before and after, women's ratio was 1.032 (P < 0.001; line 124). That dependence led to the paper's method (`PLAN.md`, line 43, here). Its secondary analysis compared each age's log death rate with the mean log rate of the three ages on each side, against 0 and against ages without yakudoshi (lines 80 to 86). The paper kept the six neighbours but
divided the rate by their arithmetic mean and tested only against 1.0. If rates rise exponentially with age, the neighbours' geometric mean equals the rate itself but their arithmetic mean is higher, so the ratios fall below 1 by construction (the fall noted on p. 8). The paper reported none of this and wrote, without a source, that
smoothing parameters "have been shown to influence model-based estimates" (p. 4).

## 4. The reanalysis

The reanalysis (`v2/`) takes each yakudoshi year as Western ages K - 2 and K - 1 together, compared with a curve fitted to nearby ages free of yakudoshi, mae-yaku and ato-yaku people. The same measure at {{placebo.pairs|f0}} other pairs ran from {{placebo.p5|f3}} to {{placebo.p95|f3}} (5th to 95th
percentile). Under the audit's rule (other pairs and curve ages),
{{placebo_audit_rule.pairs|f0}} pairs ran from {{placebo_audit_rule.p5|f3}} to {{placebo_audit_rule.p95|f3}}. With other
curves, five yakudoshi values stayed between {{summary.five_curve_min|f3}} and {{summary.five_curve_max|f3}}, and men's
kazoedoshi 25 ran from {{summary.m25_curve_min|f3}} to {{summary.m25_curve_max|f3}} (`v2/results/table2.md`). Women's kazoedoshi 19 gave
{{summary.f19_median|f3}} (95% interval {{summary.f19_lo|f3}} to {{summary.f19_hi|f3}}; up to
{{summary.f19_curve_max|f3}} with other curves), but no reference pair lies at its ages; women's pairs at 20 to 23 gave {{summary.young_pairs_min|f3}} to {{summary.young_pairs_max|f3}}. It therefore cannot show whether
mortality differs at yakudoshi ages.

## 5. Errors not named in the notice

`CORRECTIONS.md` lists every item the audit asked to fix, including the claim that no earlier study existed
(pp. 1, 3 and 8; sweep-I-yakudoshi-01), the statement that all references were checked (p. 10; sweep-H-yakudoshi-02), and how AI use was described (sweep-H-yakudoshi-03).

# Power BI implementation specification

Original dashboard design, 16:9 canvas (1440 × 810), off-white background #F4F6F8, dark navy #102B46, teal #13877E, muted orange #C66B37 for risk. White cards, restrained labels, 16 px gutters. Images in assets are Python-rendered analytical previews, not Power BI screenshots. Native PBIX and DAX runtime validation are not included.

## Import and model

Import using Get Data > Text/CSV. Rename tables exactly:

| Name | File |
|---|---|
| Unit | data/processed/unit_metrics.csv |
| Experiment | data/raw/dim_experiment.csv |
| Date | data/raw/dim_date.csv |
| Channel | data/raw/dim_channel.csv |
| Media | data/raw/fact_ads_daily.csv |
| Results | reports/experiment_results.csv |
| UpliftMetrics | reports/uplift_metrics.csv |
| UpliftCurve | reports/uplift_curve.csv |
| UpliftDeciles | reports/uplift_deciles.csv |

Set IDs, counts, flags and cents to Whole Number, dates to Date and ratios/estimates to Decimal Number. Set Date[date_key] as unique date column. Single-direction one-to-many relationships: Experiment[experiment_id] → Unit[experiment_id]; Date[date_key] → Unit[assignment_date] and Media[date_key]; Channel[channel_id] → Unit[channel_id] and Media[channel_id]. Leave Results and all Uplift tables disconnected. Never relate raw event/order facts to this mart. Use measures.dax; use percentage formatting on ratios, numeric 0.00 on pp values, USD currencies on financial measures, scientific/decimal for p-values.

## Page 1 — Experiment decision board (fixed inference)

- Header: experiment decision, subtitle "Synthetic randomized experiments | 7-day ITT".
- Top: four cards for fixed lift, Holm p, SRM p, simulated decision; use single-select Results[experiment_name] slicer.
- Middle: matrix listing four experiments (when slicer cleared), primary, control/treatment rate, effect pp, nominal CI bounds, adjusted p, decision. Use Results columns, one row per experiment, do not summarize.
- Bottom: effect interval plot if visual supports custom error bars; otherwise a table of fixed CI bounds beside lift bar. Contribution delta and guardrail flags alongside. No Date/Channel slicers on page; no drillthrough from descriptive slices. Use clear distinction between purchase and activation.

## Page 2 — Diagnostic and economics (descriptive)

- Slicers: Experiment (single select), assignment date, acquisition channel, device. Do not include arm slicer because rates compare both arms.
- Cards: assigned users, control rate, treatment rate, lift pp, contribution delta, refund delta pp.
- Middle: daily assignment counts by arm (date axis); exposure rate by arm.
- Bottom: contribution per user by arm, refund risk by arm; channel segment matrix showing assigned counts, purchase/activation and contribution. Label slice estimates descriptive, not significance tests. Date represents cohort assignment date, not transaction date.

## Page 3 — Campaign uplift (fixed holdout)

- Cards: holdout users, Qini area, AUUC, top20 lift pp, policy gain per 1,000.
- Middle: line chart UpliftCurve[fraction_targeted] on continuous axis; incremental_per_eligible and random_baseline on y (format percent, no sum; one row per fraction).
- Bottom: UpliftDeciles[decile] sorted ascending, observed_ipw_uplift vs predicted_uplift; display as percentages. Caption "Top decile = highest predicted uplift".
- Include policy contrast interval from UpliftMetrics; all visuals fixed, no demographic or date filters. Not a production targeting tool.

## Page 4 — Acquisition context

Date and channel slicers; media spend, CTR, CPC, CPM; trend by media date; channel comparison of impressions/clicks/spend. Only paid media present. Do not calculate conversion, ROAS or CPA using experiment orders. This page is disconnected from experiment decisions except common descriptive Date/Channel dimensions.

## User acceptance tests

With no filters, each experiment's assigned counts, primary rates, pp lift and contribution delta must match reports/experiment_results.csv. Cross-check user sum contribution against cents field divided by 100. Selecting date/channel changes descriptive measures only; results and uplift tables remain fixed. Check null/empty groups yield BLANK rather than misleading rates. Verify no total displays a mixed primary rate or p-value. Export your own PBIX and screenshots after testing in Power BI Desktop.

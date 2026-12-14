# Warehouse and data dictionary

Source files are fictional and deterministic. All dates use calendar days; currency amounts are integer USD cents. Primary and foreign keys are enforced in SQLite DDL. The date, channel and user dimensions are conformed across compatible facts; independent facts must not be joined at raw detail on user alone.

| File/table | Grain and columns |
|---|---|
| dim_date | One calendar day; date key and calendar attributes |
| dim_channel | One acquisition channel; channel ID, name and paid flag |
| dim_experiment | One experiment; experiment ID/name, primary event, design parameters |
| dim_user | One eligible user; acquisition channel, device, pre-assignment sessions (30d), orders (90d), high intent binary, tenure days |
| fact_assignments | One user assignment; experiment, date, treatment (0 control / 1 treatment), exposure indicator and contact cost cents |
| fact_events | One event; event ID, user ID, date and event name |
| fact_orders | One order; order ID, user ID, date, gross/discount/refund and net COGS cents; net sales derived in SQL |
| fact_ads_daily | One paid channel × date; impressions, clicks, spend cents; separate contextual source |

The exact column names and constraints are in sql/01_schema.sql. Event and commerce outcomes are aggregated separately to user grain in sql/02_views.sql with a 7-day window, then joined to assignments; zero outcomes remain as zeros. The exported unit_metrics contains pre-assignment features, primary_success, purchase, activation, refunded, orders, net_cents, cogs_cents, discount_cents, contribution_cents and mature flag. experiment_arm and daily_arm are descriptive summaries; do not append to user-level data.

Uplift holdout contains user ID, treatment, observed primary outcome, predicted uplift, IPW evaluation signal, top20 flag and decile (1 highest score). Training IDs are available for overlap checks. Statistical inference outputs have one row per experiment, while uplift metrics represent a single fixed campaign holdout. Never re-aggregate p-values, intervals, Qini or AUUC across slices.

![Star schema](../assets/star_schema.png)

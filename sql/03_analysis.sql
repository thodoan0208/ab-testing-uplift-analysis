-- Q1 arm scorecard ITT, primary outcome differs by experiment
SELECT experiment_name,primary_event,treatment,assigned,exposed,successes,ROUND(100.0*successes/NULLIF(assigned,0),3) primary_rate_pct,
 ROUND(net_cents/100.0/assigned,3) net_revenue_per_assigned_usd,ROUND(contribution_cents/100.0/assigned,3) contribution_per_assigned_usd,
 ROUND(100.0*refunded/assigned,3) refund_per_assigned_pct FROM v_experiment_arm ORDER BY experiment_id,treatment;
-- Q2 observed lift, not standalone hypothesis test
SELECT t.experiment_name,t.primary_event,ROUND(100.0*c.successes/c.assigned,3) control_pct,ROUND(100.0*t.successes/t.assigned,3) treatment_pct,
 ROUND(100.0*(1.0*t.successes/t.assigned-1.0*c.successes/c.assigned),3) absolute_lift_pp,
 ROUND(100.0*(1.0*t.successes/t.assigned/NULLIF(1.0*c.successes/c.assigned,0)-1),3) relative_lift_pct,
 ROUND((1.0*t.contribution_cents/t.assigned-1.0*c.contribution_cents/c.assigned)/100,3) contribution_delta_usd
FROM v_experiment_arm t JOIN v_experiment_arm c ON t.experiment_id=c.experiment_id AND c.treatment=0 WHERE t.treatment=1;
-- Q3 campaign pre-specified moderator (exploratory)
SELECT high_intent,treatment,COUNT(*) assigned,SUM(primary_success) successes,ROUND(100.0*SUM(primary_success)/COUNT(*),3) rate_pct
FROM v_unit_metrics WHERE experiment_id=1 AND mature=1 GROUP BY high_intent,treatment;
-- Q4 channel-level background spend (no experiment revenue allocation)
SELECT c.channel_name,SUM(a.impressions) impressions,SUM(a.clicks) clicks,SUM(a.spend_cents)/100.0 spend_usd,
 ROUND(100.0*SUM(a.clicks)/NULLIF(SUM(a.impressions),0),2) ctr_pct,
 ROUND(SUM(a.spend_cents)/100.0/NULLIF(SUM(a.clicks),0),2) cpc_usd
FROM fact_ads_daily a JOIN dim_channel c ON c.channel_id=a.channel_id GROUP BY c.channel_name;
-- Q5 snapshot counts by assignment date (not peeking or cumulative decision)
SELECT assignment_date,experiment_id,treatment,COUNT(*) assigned,SUM(primary_success) successes
FROM v_unit_metrics WHERE mature=1 GROUP BY assignment_date,experiment_id,treatment ORDER BY assignment_date,experiment_id,treatment;
-- Q6 reconciliation of observed order data and unit outcomes
SELECT (SELECT COUNT(*) FROM fact_assignments)-(SELECT COUNT(*) FROM v_unit_metrics) unit_delta,
 (SELECT COUNT(*) FROM fact_orders)-(SELECT SUM(orders) FROM v_unit_metrics) order_delta,
 (SELECT SUM(gross_cents-discount_cents-refund_cents) FROM fact_orders)-(SELECT SUM(net_cents) FROM v_unit_metrics) revenue_delta_cents;

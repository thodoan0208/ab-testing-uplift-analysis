-- Intent-to-treat: preserve ALL assigned users, including never exposed and zero outcomes.
CREATE VIEW v_unit_metrics AS
WITH ev AS (
 SELECT a.user_id,MAX(CASE WHEN e.event_name=x.primary_event THEN 1 ELSE 0 END) primary_success,
 MAX(CASE WHEN e.event_name='purchase' THEN 1 ELSE 0 END) purchase,
 MAX(CASE WHEN e.event_name='activation' THEN 1 ELSE 0 END) activation,
 MAX(CASE WHEN e.event_name='refund' THEN 1 ELSE 0 END) refunded
 FROM fact_assignments a JOIN dim_experiment x ON x.experiment_id=a.experiment_id
 LEFT JOIN fact_events e ON e.user_id=a.user_id AND e.event_date>=a.assignment_date
 AND julianday(e.event_date)-julianday(a.assignment_date)<x.window_days GROUP BY a.user_id
), ord AS (
 SELECT a.user_id,COUNT(o.order_id) orders,COALESCE(SUM(o.gross_cents-o.discount_cents-o.refund_cents),0) net_cents,
 COALESCE(SUM(o.net_cogs_cents),0) cogs_cents,COALESCE(SUM(o.discount_cents),0) discount_cents
 FROM fact_assignments a JOIN dim_experiment x ON x.experiment_id=a.experiment_id
 LEFT JOIN fact_orders o ON o.user_id=a.user_id AND o.order_date>=a.assignment_date
 AND julianday(o.order_date)-julianday(a.assignment_date)<x.window_days GROUP BY a.user_id
)
SELECT a.*,x.experiment_name,x.primary_event,u.channel_id,c.channel_name,c.is_paid,u.device,u.prior_sessions_30d,u.prior_orders_90d,u.high_intent,u.tenure_days,
 ev.primary_success,ev.purchase,ev.activation,ev.refunded,ord.orders,ord.net_cents,ord.cogs_cents,ord.discount_cents,
 ord.net_cents-ord.cogs_cents-a.contact_cost_cents contribution_cents,
 CASE WHEN julianday('2026-11-04')-julianday(a.assignment_date)>=x.window_days-1 THEN 1 ELSE 0 END mature
FROM fact_assignments a JOIN dim_user u ON u.user_id=a.user_id JOIN dim_channel c ON c.channel_id=u.channel_id
JOIN dim_experiment x ON x.experiment_id=a.experiment_id JOIN ev ON ev.user_id=a.user_id JOIN ord ON ord.user_id=a.user_id;
CREATE VIEW v_experiment_arm AS
SELECT experiment_id,experiment_name,primary_event,treatment,COUNT(*) assigned,SUM(exposed) exposed,
 SUM(primary_success) successes,SUM(purchase) purchasers,SUM(refunded) refunded,
 SUM(net_cents) net_cents,SUM(contribution_cents) contribution_cents,SUM(contact_cost_cents) contact_cost_cents,
 SUM(1.0*contribution_cents*contribution_cents) contribution_sumsq_cents
FROM v_unit_metrics WHERE mature=1 GROUP BY experiment_id,experiment_name,primary_event,treatment;
CREATE VIEW v_daily_arm AS
SELECT assignment_date,experiment_id,treatment,channel_id,device,COUNT(*) assigned,SUM(primary_success) successes,
 SUM(purchase) purchasers,SUM(refunded) refunded,SUM(net_cents) net_cents,SUM(contribution_cents) contribution_cents
FROM v_unit_metrics WHERE mature=1 GROUP BY assignment_date,experiment_id,treatment,channel_id,device;

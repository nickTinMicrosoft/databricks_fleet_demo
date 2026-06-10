-- ============================================================
-- Fleet KPI Dashboard Queries
-- Databricks SQL Dashboard
-- ============================================================
-- Import these queries into a Databricks SQL Dashboard.
-- Each query maps to one dashboard panel/widget.
-- ============================================================

-- Dashboard Panel: Fleet Overview KPIs
-- Description: Top-level summary cards showing fleet health at a glance
SELECT
    COUNT(DISTINCT s.vehicle_id) AS total_vehicles,
    COUNT(DISTINCT CASE 
        WHEN s.event_date = CURRENT_DATE() THEN s.vehicle_id 
    END) AS active_today,
    COALESCE(SUM(d.miles_driven), 0) AS total_miles_driven,
    ROUND(COALESCE(SUM(d.total_idle_minutes), 0) / 60.0, 1) AS total_idle_hours,
    ROUND(COALESCE(SUM(d.estimated_idle_fuel_gallons), 0) * 3.50, 2) AS total_idle_cost_usd,
    ROUND(AVG(h.health_score), 1) AS avg_fleet_health_score,
    SUM(CASE WHEN h.risk_tier = 'high_risk' THEN 1 ELSE 0 END) AS high_risk_vehicle_count
FROM fleet_demo.silver.fleet_telemetry s
LEFT JOIN fleet_demo.gold.fleet_daily_summary d 
    ON s.vehicle_id = d.vehicle_id AND s.event_date = d.event_date
LEFT JOIN fleet_demo.gold.vehicle_health_scores h 
    ON s.vehicle_id = h.vehicle_id;


-- Dashboard Panel: Vehicle Health Heatmap
-- Description: Health score per vehicle — red/yellow/green visualization
SELECT
    vehicle_id,
    vehicle_type,
    health_score,
    risk_tier,
    total_readings,
    alert_readings,
    overheat_count,
    low_fuel_count,
    low_tire_count,
    low_battery_count,
    dtc_count
FROM fleet_demo.gold.vehicle_health_scores
ORDER BY health_score ASC;


-- Dashboard Panel: Fuel Efficiency by Vehicle Type
-- Description: Average fuel consumption and efficiency metrics grouped by vehicle type
SELECT
    vehicle_type,
    COUNT(DISTINCT vehicle_id) AS vehicle_count,
    ROUND(AVG(avg_fuel_level_pct), 1) AS avg_fuel_level_pct,
    ROUND(AVG(min_fuel_level_pct), 1) AS avg_min_fuel_level_pct,
    ROUND(SUM(miles_driven) * 1.0 / NULLIF(SUM(estimated_idle_fuel_gallons), 0), 1) AS miles_per_idle_gallon,
    ROUND(AVG(total_idle_minutes), 1) AS avg_idle_minutes_per_vehicle,
    ROUND(SUM(estimated_idle_fuel_gallons), 2) AS total_fuel_wasted_gallons,
    ROUND(SUM(estimated_idle_fuel_gallons) * 3.50, 2) AS total_fuel_waste_cost_usd
FROM fleet_demo.gold.fleet_daily_summary
GROUP BY vehicle_type
ORDER BY total_fuel_waste_cost_usd DESC;


-- Dashboard Panel: Top Idling Vehicles (Bar Chart)
-- Description: The worst offenders for idling — actionable for fleet managers
SELECT
    vehicle_id,
    vehicle_type,
    driver_id,
    total_idle_minutes,
    total_idle_hours,
    estimated_fuel_waste_gallons,
    estimated_fuel_cost_usd
FROM fleet_demo.gold.fleet_idling_leaders
ORDER BY total_idle_minutes DESC
LIMIT 10;


-- Dashboard Panel: Anomaly Timeline
-- Description: Alert count over time — detect trends and spikes
SELECT
    event_date,
    health_status,
    COUNT(*) AS alert_count
FROM fleet_demo.silver.fleet_telemetry
WHERE health_status != 'normal'
GROUP BY event_date, health_status
ORDER BY event_date ASC, alert_count DESC;


-- Dashboard Panel: Geographic Spread (Map Visualization)
-- Description: Latest known position of each vehicle — use with map widget
SELECT
    vehicle_id,
    vehicle_type,
    driver_id,
    latitude,
    longitude,
    speed_mph,
    health_status,
    event_timestamp
FROM (
    SELECT
        *,
        ROW_NUMBER() OVER (PARTITION BY vehicle_id ORDER BY event_timestamp DESC) AS rn
    FROM fleet_demo.silver.fleet_telemetry
)
WHERE rn = 1
ORDER BY vehicle_id;

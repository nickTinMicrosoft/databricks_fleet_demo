# Databricks notebook source

# COMMAND ----------

# MAGIC %md
# MAGIC # 🥇 Gold: Business-Ready Analytics
# MAGIC 
# MAGIC ## 🔥 Killer Capability: SQL Warehouse — Business Users Query with Plain SQL
# MAGIC - No code required for analysts — connect Power BI, Tableau, or use Databricks SQL directly
# MAGIC - Pre-aggregated tables = sub-second query performance
# MAGIC - Unity Catalog governance — row/column level security, data lineage
# MAGIC 
# MAGIC **What you're seeing:** We create business-ready summary tables that fleet managers
# MAGIC can query directly. No data engineering knowledge needed to answer "Which vehicles are costing us money?"

# COMMAND ----------

# MAGIC %md
# MAGIC ### Gold Table 1: Fleet Daily Summary
# MAGIC One row per vehicle per day — the foundation for all fleet KPI dashboards.

# COMMAND ----------

spark.sql("""
    CREATE OR REPLACE TABLE fleet_demo.gold.fleet_daily_summary AS
    SELECT
        vehicle_id,
        vehicle_type,
        driver_id,
        event_date,
        -- Performance metrics
        ROUND(AVG(speed_mph), 1) AS avg_speed_mph,
        ROUND(MAX(speed_mph), 1) AS max_speed_mph,
        ROUND(AVG(fuel_level_pct), 1) AS avg_fuel_level_pct,
        ROUND(MIN(fuel_level_pct), 1) AS min_fuel_level_pct,
        ROUND(AVG(engine_temp_f), 1) AS avg_engine_temp_f,
        ROUND(MAX(engine_temp_f), 1) AS max_engine_temp_f,
        -- Utilization metrics
        MAX(odometer_miles) - MIN(odometer_miles) AS miles_driven,
        SUM(idle_minutes) AS total_idle_minutes,
        ROUND(SUM(idle_minutes) * 0.5, 2) AS estimated_idle_fuel_gallons,
        -- Health metrics
        COUNT(*) AS total_readings,
        SUM(CASE WHEN health_status != 'normal' THEN 1 ELSE 0 END) AS alert_count,
        SUM(CASE WHEN diagnostic_code IS NOT NULL THEN 1 ELSE 0 END) AS dtc_count
    FROM fleet_demo.silver.fleet_telemetry
    GROUP BY vehicle_id, vehicle_type, driver_id, event_date
    ORDER BY event_date DESC, vehicle_id
""")

print("✅ Gold table created: fleet_demo.gold.fleet_daily_summary")
display(spark.table("fleet_demo.gold.fleet_daily_summary").limit(10))

# COMMAND ----------

# MAGIC %md
# MAGIC ### Gold Table 2: Fleet Idling Leaders
# MAGIC Top vehicles by idle time — these are costing you money (fuel + wear + emissions).

# COMMAND ----------

spark.sql("""
    CREATE OR REPLACE TABLE fleet_demo.gold.fleet_idling_leaders AS
    SELECT
        vehicle_id,
        vehicle_type,
        driver_id,
        SUM(idle_minutes) AS total_idle_minutes,
        ROUND(SUM(idle_minutes) / 60.0, 1) AS total_idle_hours,
        -- Estimated fuel waste: ~0.5 gal/hr for trucks, 0.3 for sedans
        ROUND(
            CASE 
                WHEN vehicle_type IN ('utility_truck', 'van') 
                THEN SUM(idle_minutes) / 60.0 * 0.5
                ELSE SUM(idle_minutes) / 60.0 * 0.3
            END, 2
        ) AS estimated_fuel_waste_gallons,
        -- Cost estimate at $3.50/gallon
        ROUND(
            CASE 
                WHEN vehicle_type IN ('utility_truck', 'van') 
                THEN SUM(idle_minutes) / 60.0 * 0.5 * 3.50
                ELSE SUM(idle_minutes) / 60.0 * 0.3 * 3.50
            END, 2
        ) AS estimated_fuel_cost_usd,
        COUNT(*) AS reading_count
    FROM fleet_demo.silver.fleet_telemetry
    WHERE idle_minutes > 0
    GROUP BY vehicle_id, vehicle_type, driver_id
    ORDER BY total_idle_minutes DESC
    LIMIT 10
""")

print("✅ Gold table created: fleet_demo.gold.fleet_idling_leaders")
display(spark.table("fleet_demo.gold.fleet_idling_leaders"))

# COMMAND ----------

# MAGIC %md
# MAGIC ### Gold Table 3: Vehicle Health Scores
# MAGIC A composite health score per vehicle: 100 = perfect, 0 = constant alerts.
# MAGIC Formula: `100 * (1 - alert_count / total_readings)`

# COMMAND ----------

spark.sql("""
    CREATE OR REPLACE TABLE fleet_demo.gold.vehicle_health_scores AS
    SELECT
        vehicle_id,
        vehicle_type,
        driver_id,
        COUNT(*) AS total_readings,
        SUM(CASE WHEN health_status != 'normal' THEN 1 ELSE 0 END) AS alert_readings,
        SUM(CASE WHEN health_status = 'overheating' THEN 1 ELSE 0 END) AS overheat_count,
        SUM(CASE WHEN health_status = 'low_fuel' THEN 1 ELSE 0 END) AS low_fuel_count,
        SUM(CASE WHEN health_status = 'low_tire' THEN 1 ELSE 0 END) AS low_tire_count,
        SUM(CASE WHEN health_status = 'low_battery' THEN 1 ELSE 0 END) AS low_battery_count,
        SUM(CASE WHEN diagnostic_code IS NOT NULL THEN 1 ELSE 0 END) AS dtc_count,
        -- Composite health score (0-100)
        ROUND(
            100.0 * (1.0 - 
                CAST(SUM(CASE WHEN health_status != 'normal' THEN 1 ELSE 0 END) AS DOUBLE) 
                / COUNT(*)
            ), 1
        ) AS health_score,
        -- Risk tier
        CASE
            WHEN 100.0 * (1.0 - CAST(SUM(CASE WHEN health_status != 'normal' THEN 1 ELSE 0 END) AS DOUBLE) / COUNT(*)) >= 90 THEN 'low_risk'
            WHEN 100.0 * (1.0 - CAST(SUM(CASE WHEN health_status != 'normal' THEN 1 ELSE 0 END) AS DOUBLE) / COUNT(*)) >= 70 THEN 'medium_risk'
            ELSE 'high_risk'
        END AS risk_tier
    FROM fleet_demo.silver.fleet_telemetry
    GROUP BY vehicle_id, vehicle_type, driver_id
    ORDER BY health_score ASC
""")

print("✅ Gold table created: fleet_demo.gold.vehicle_health_scores")
display(spark.table("fleet_demo.gold.vehicle_health_scores"))

# COMMAND ----------

# MAGIC %md
# MAGIC ### 📊 Quick Fleet Overview

# COMMAND ----------

# Executive summary — the kind of thing a fleet manager sees first thing in the morning
display(spark.sql("""
    SELECT
        COUNT(DISTINCT vehicle_id) AS total_vehicles,
        ROUND(AVG(health_score), 1) AS avg_fleet_health_score,
        SUM(CASE WHEN risk_tier = 'high_risk' THEN 1 ELSE 0 END) AS high_risk_vehicles,
        SUM(CASE WHEN risk_tier = 'medium_risk' THEN 1 ELSE 0 END) AS medium_risk_vehicles,
        SUM(dtc_count) AS total_diagnostic_codes
    FROM fleet_demo.gold.vehicle_health_scores
"""))

# COMMAND ----------

# MAGIC %md
# MAGIC ### 💡 Key Takeaways for Gold
# MAGIC 
# MAGIC | Feature | Benefit |
# MAGIC |---------|---------|
# MAGIC | Pre-aggregated Tables | Sub-second dashboard queries |
# MAGIC | Plain SQL | Business analysts self-serve — no tickets needed |
# MAGIC | Unity Catalog | Governance, lineage, access control built-in |
# MAGIC | Idling Analysis | Direct $ cost attribution → actionable savings |
# MAGIC | Health Scores | Predictive maintenance prioritization |
# MAGIC 
# MAGIC **Next up:** Bonus — ML anomaly detection with MLflow! →

# Databricks notebook source

# COMMAND ----------

# MAGIC %md
# MAGIC # 🥈 Silver: Clean, Deduplicate, Enrich
# MAGIC 
# MAGIC ## 🔥 Killer Capability: Delta Lake MERGE + Time Travel
# MAGIC - **MERGE (Upsert):** Insert new readings, update existing ones — no duplicates ever
# MAGIC - **Time Travel:** Query any previous version of the data (audit, rollback, debugging)
# MAGIC - **ACID Transactions:** Even with concurrent writers, data stays consistent
# MAGIC 
# MAGIC **What you're seeing:** We take raw Bronze data, apply business rules (health classification),
# MAGIC filter garbage, and upsert into a clean Silver table.

# COMMAND ----------

# MAGIC %md
# MAGIC ### Step 1: Read from Bronze and Apply Transformations

# COMMAND ----------

from pyspark.sql.functions import (
    col, when, lit, to_timestamp, date_format, current_timestamp
)

# Read from Bronze
bronze_df = spark.table("fleet_demo.bronze.fleet_telemetry")

# COMMAND ----------

# Apply data quality rules and enrich with health_status
# Business logic:
#   - engine_temp_f >= 260 → "overheating" (critical)
#   - fuel_level_pct < 10  → "low_fuel" (warning)
#   - tire_pressure_psi < 28 → "low_tire" (warning)
#   - battery_voltage < 12.0 → "low_battery" (warning)
#   - otherwise → "normal"

silver_df = (
    bronze_df
    # Filter malformed records — must have vehicle_id and timestamp
    .filter(col("vehicle_id").isNotNull())
    .filter(col("timestamp").isNotNull())
    # Filter physically impossible values
    .filter(col("speed_mph") >= 0)
    .filter(col("speed_mph") <= 200)
    .filter(col("fuel_level_pct").between(0, 100))
    # Enrich: classify vehicle health based on sensor thresholds
    .withColumn(
        "health_status",
        when(col("engine_temp_f") >= 260, lit("overheating"))
        .when(col("fuel_level_pct") < 10, lit("low_fuel"))
        .when(col("tire_pressure_psi") < 28, lit("low_tire"))
        .when(col("battery_voltage") < 12.0, lit("low_battery"))
        .otherwise(lit("normal"))
    )
    # Add processing metadata
    .withColumn("_processed_at", current_timestamp())
    # Parse timestamp string to proper timestamp type
    .withColumn("event_timestamp", to_timestamp(col("timestamp")))
    .withColumn("event_date", date_format(col("event_timestamp"), "yyyy-MM-dd"))
)

print(f"✅ Silver transform applied: {silver_df.count()} valid readings")

# COMMAND ----------

# MAGIC %md
# MAGIC ### Step 2: Delta MERGE — Upsert (Deduplicate on Write)
# MAGIC 
# MAGIC The MERGE pattern: if a reading with the same `vehicle_id + timestamp` already exists, update it.
# MAGIC Otherwise, insert it. This guarantees **no duplicates** even if the pipeline re-runs.

# COMMAND ----------

# Create the Silver table if it doesn't exist
spark.sql("""
    CREATE TABLE IF NOT EXISTS fleet_demo.silver.fleet_telemetry (
        vehicle_id STRING,
        vehicle_type STRING,
        driver_id STRING,
        latitude DOUBLE,
        longitude DOUBLE,
        speed_mph DOUBLE,
        fuel_level_pct DOUBLE,
        engine_temp_f DOUBLE,
        odometer_miles INT,
        tire_pressure_psi DOUBLE,
        battery_voltage DOUBLE,
        diagnostic_code STRING,
        idle_minutes INT,
        timestamp STRING,
        event_timestamp TIMESTAMP,
        event_date STRING,
        health_status STRING,
        _ingested_at TIMESTAMP,
        _source_file STRING,
        _processed_at TIMESTAMP
    )
    USING DELTA
    PARTITIONED BY (event_date)
""")

# COMMAND ----------

# MERGE — the heart of Silver layer deduplication
# Match on vehicle_id + timestamp (natural composite key)
# If matched: update all fields (latest wins)
# If not matched: insert the new reading

silver_df.createOrReplaceTempView("silver_updates")

spark.sql("""
    MERGE INTO fleet_demo.silver.fleet_telemetry AS target
    USING silver_updates AS source
    ON target.vehicle_id = source.vehicle_id 
       AND target.timestamp = source.timestamp
    WHEN MATCHED THEN
        UPDATE SET
            target.speed_mph = source.speed_mph,
            target.fuel_level_pct = source.fuel_level_pct,
            target.engine_temp_f = source.engine_temp_f,
            target.health_status = source.health_status,
            target.diagnostic_code = source.diagnostic_code,
            target.idle_minutes = source.idle_minutes,
            target._processed_at = source._processed_at
    WHEN NOT MATCHED THEN
        INSERT *
""")

print("✅ MERGE complete — duplicates handled, new readings inserted")

# COMMAND ----------

# MAGIC %md
# MAGIC ### ✅ Step 3: Validate Silver Table

# COMMAND ----------

# Summary stats for Silver
display(spark.sql("""
    SELECT 
        COUNT(*) as total_readings,
        COUNT(DISTINCT vehicle_id) as unique_vehicles,
        ROUND(AVG(speed_mph), 1) as avg_speed,
        ROUND(AVG(engine_temp_f), 1) as avg_engine_temp,
        SUM(CASE WHEN health_status != 'normal' THEN 1 ELSE 0 END) as alert_count
    FROM fleet_demo.silver.fleet_telemetry
"""))

# COMMAND ----------

# Health status distribution — how healthy is our fleet?
display(spark.sql("""
    SELECT health_status, COUNT(*) as reading_count
    FROM fleet_demo.silver.fleet_telemetry
    GROUP BY health_status
    ORDER BY reading_count DESC
"""))

# COMMAND ----------

# MAGIC %md
# MAGIC ### 🕐 Step 4: Time Travel Demo
# MAGIC 
# MAGIC Delta Lake keeps a full history of every change. Query any previous version — perfect for:
# MAGIC - **Audit:** What did the data look like yesterday?
# MAGIC - **Debugging:** Which pipeline run introduced bad data?
# MAGIC - **Rollback:** Oops, revert to version N instantly

# COMMAND ----------

# See the history of changes to our Silver table
display(spark.sql("DESCRIBE HISTORY fleet_demo.silver.fleet_telemetry"))

# COMMAND ----------

# Time travel: query a previous version (version 0 = first write)
# In a real scenario, you'd compare versions to find data quality regressions
display(spark.sql("""
    SELECT COUNT(*) as readings_at_version_0
    FROM fleet_demo.silver.fleet_telemetry VERSION AS OF 0
"""))

# COMMAND ----------

# MAGIC %md
# MAGIC ### 💡 Key Takeaways for Silver
# MAGIC 
# MAGIC | Feature | Benefit |
# MAGIC |---------|---------|
# MAGIC | MERGE (Upsert) | Idempotent pipeline — rerun safely, no duplicates |
# MAGIC | Health Classification | Business logic applied once, used everywhere |
# MAGIC | Data Quality Filters | Bad data stays in Bronze, clean data in Silver |
# MAGIC | Time Travel | Full audit trail + instant rollback |
# MAGIC | Partitioning | Query performance — only scan relevant dates |
# MAGIC 
# MAGIC **Next up:** Gold layer — aggregate for business KPIs! →

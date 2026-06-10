# Databricks notebook source

# COMMAND ----------

# MAGIC %md
# MAGIC # 🥉 Bronze: Raw Fleet Telemetry Ingestion
# MAGIC 
# MAGIC ## 🔥 Killer Capability: Auto Loader
# MAGIC - Automatically discovers new files as they land in cloud storage
# MAGIC - Handles schema evolution (new fields added? no pipeline break)
# MAGIC - Exactly-once processing — no duplicates, no missed files
# MAGIC - Scales from 10 files/day to 10 million files/day — same code
# MAGIC 
# MAGIC **What you're seeing:** We have raw JSON files landing in blob storage from 50 fleet vehicles.
# MAGIC Auto Loader picks them up, infers the schema, and writes to a Delta table — zero manual intervention.

# COMMAND ----------

# MAGIC %md
# MAGIC ### Step 1: Configure Auto Loader Stream
# MAGIC Auto Loader uses `cloudFiles` format to watch a directory. As new files arrive, they're processed exactly once.

# COMMAND ----------

# Configuration — in production, these come from Unity Catalog or a config table
LANDING_PATH = "/mnt/landing/fleet_telemetry/"
CHECKPOINT_PATH = "/mnt/checkpoints/fleet_bronze"
TARGET_TABLE = "fleet_demo.bronze.fleet_telemetry"

# COMMAND ----------

# Auto Loader — watches a folder, processes new files automatically
# Key options:
#   - cloudFiles.format: source file format (json, csv, parquet, avro)
#   - inferColumnTypes: auto-detect int, double, boolean (not just string)
#   - schemaEvolutionMode: if new fields appear in JSON, add columns automatically
raw_stream = (
    spark.readStream
    .format("cloudFiles")
    .option("cloudFiles.format", "json")
    .option("cloudFiles.inferColumnTypes", "true")
    .option("cloudFiles.schemaEvolutionMode", "addNewColumns")  # Schema evolution!
    .option("cloudFiles.schemaLocation", f"{CHECKPOINT_PATH}/_schema")
    .load(LANDING_PATH)
)

# Add ingestion metadata — know WHEN and WHERE each record was loaded
from pyspark.sql.functions import current_timestamp, input_file_name

raw_with_metadata = (
    raw_stream
    .withColumn("_ingested_at", current_timestamp())        # When did we load it?
    .withColumn("_source_file", input_file_name())          # Which file did it come from?
)

# COMMAND ----------

# MAGIC %md
# MAGIC ### Step 2: Write to Bronze Delta Table
# MAGIC - `trigger(availableNow=True)` — process all available files, then stop (great for batch-like streaming)
# MAGIC - In production, use `trigger(processingTime="30 seconds")` for continuous streaming

# COMMAND ----------

# Write to Bronze Delta table — raw data, untouched, with metadata
# This is the "land and expand" pattern: get data in first, clean later
(
    raw_with_metadata.writeStream
    .format("delta")
    .option("checkpointLocation", CHECKPOINT_PATH)  # Exactly-once guarantee lives here
    .option("mergeSchema", "true")                  # Allow schema evolution on write too
    .outputMode("append")
    .trigger(availableNow=True)                     # Process all pending files now
    .toTable(TARGET_TABLE)
)

# COMMAND ----------

# MAGIC %md
# MAGIC ### ✅ Step 3: Validate — Data Landed in Bronze
# MAGIC Quick sanity check: how many readings do we have? What does the data look like?

# COMMAND ----------

# How many readings made it in?
display(spark.sql(f"""
    SELECT 
        COUNT(*) as total_readings,
        COUNT(DISTINCT vehicle_id) as unique_vehicles,
        MIN(timestamp) as earliest_reading,
        MAX(timestamp) as latest_reading
    FROM {TARGET_TABLE}
"""))

# COMMAND ----------

# Show a sample — notice the raw JSON fields plus our metadata columns
display(spark.sql(f"""
    SELECT vehicle_id, vehicle_type, speed_mph, engine_temp_f, 
           timestamp, _ingested_at, _source_file
    FROM {TARGET_TABLE}
    LIMIT 5
"""))

# COMMAND ----------

# MAGIC %md
# MAGIC ### 💡 Key Takeaways for Bronze
# MAGIC 
# MAGIC | Feature | Benefit |
# MAGIC |---------|---------|
# MAGIC | Auto Loader | No cron jobs, no file listing, no missed files |
# MAGIC | Schema Evolution | New sensor added? Pipeline doesn't break |
# MAGIC | Exactly-Once | Checkpoint guarantees no duplicates |
# MAGIC | Delta Format | Time travel, ACID transactions, fast queries |
# MAGIC | Metadata Columns | Full audit trail — which file, when loaded |
# MAGIC 
# MAGIC **Next up:** Silver layer — clean, deduplicate, and enrich! →

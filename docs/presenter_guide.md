# Presenter Guide — Databricks Fleet IoT Demo

## 🎯 Demo Objective

Show a complete **Medallion Architecture pipeline** (Bronze → Silver → Gold + ML) in 15-20 minutes using fleet vehicle IoT data. Demonstrate that Databricks handles ingestion, transformation, analytics, and ML in one unified platform.

---

## ✅ Pre-Demo Setup Checklist

| # | Task | Status |
|---|------|--------|
| 1 | Databricks workspace accessible and cluster running (14.3 LTS ML Runtime) | ☐ |
| 2 | Unity Catalog: `fleet_demo` catalog with `bronze`, `silver`, `gold` schemas created | ☐ |
| 3 | Storage mount: `/mnt/landing/fleet_telemetry/` configured (ADLS Gen2 or DBFS) | ☐ |
| 4 | Sample data generated: Run `python generate_fleet_data.py` and upload to mount | ☐ |
| 5 | All 4 notebooks imported to workspace (`/Shared/fleet_demo/`) | ☐ |
| 6 | SQL Dashboard created with queries from `fleet_kpi_dashboard.sql` | ☐ |
| 7 | Cluster pre-warmed (run a simple `spark.sql("SELECT 1")` to avoid cold start) | ☐ |
| 8 | Browser tabs pre-opened: Notebooks, Dashboard, MLflow Experiments | ☐ |
| 9 | Backup: Screenshots of expected output in case of live demo failure | ☐ |
| 10 | Test run: Execute all 4 notebooks end-to-end at least once | ☐ |

---

## 🎬 Timed Demo Script

### [0:00 - 1:30] Opening — Set the Stage

**Say:**
> "Imagine you manage a fleet of 50 vehicles — trucks, vans, sedans — all sending telemetry every 30 seconds. Speed, fuel, engine temperature, GPS coordinates, diagnostic codes. That's thousands of readings per hour. How do you turn that firehose of raw data into actionable insights?"
>
> "Today I'll show you the complete journey — from raw JSON files landing in storage all the way to an ML model detecting failing engines — in one unified platform. This is the Medallion Architecture on Databricks."

**Show:** Quick view of the raw JSON files in storage (or the data generator output).

---

### [1:30 - 5:00] Bronze — Raw Ingestion with Auto Loader

**Open:** `01_bronze_ingestion.py`

**Say:**
> "Bronze is our landing zone. Raw data, untouched, with metadata. The star here is Auto Loader."

**Run:** Cells 1-3 (configure stream, write to Delta, validate)

**Highlight while waiting:**
- "Notice: 5 lines of code. That's it. No cron jobs, no file-listing logic, no deduplication code."
- "Schema evolution — if tomorrow a new sensor is added to the JSON, this pipeline doesn't break."
- "Exactly-once semantics from the checkpoint. Rerun this 10 times, same result."

**Show results:** Count of records, sample data with `_ingested_at` and `_source_file` columns.

---

### [5:00 - 9:00] Silver — Clean + Enrich with Delta MERGE

**Open:** `02_silver_transform.py`

**Say:**
> "Silver is where we apply business logic. Clean bad data, classify vehicle health, and deduplicate."

**Run:** Cells sequentially

**Highlight:**
- "The `health_status` column — one CASE statement, but now every downstream consumer knows if a vehicle is overheating."
- "MERGE — this is the magic. Same vehicle, same timestamp? Update. New reading? Insert. Pipeline is idempotent — run it 100 times, same result."
- "Time Travel — watch this." *(Run the DESCRIBE HISTORY query)*
- "I can query any previous version of this table. For auditors, this is gold."

**Show:** Health status distribution, time travel history.

---

### [9:00 - 13:00] Gold — Business-Ready Analytics

**Open:** `03_gold_analytics.py`

**Say:**
> "Gold is what business users see. Pre-aggregated, fast, queryable with plain SQL."

**Run:** All three CREATE TABLE statements

**Highlight:**
- "Fleet daily summary — one row per vehicle per day. Connect Power BI, done."
- "Idling leaders — these 10 vehicles are wasting $X in fuel. That's a meeting with drivers."
- "Health scores — 0 to 100. Red, yellow, green. Fleet manager opens their dashboard, sees this immediately."

**Show:** Quick executive summary query results.

**Transition:**
> "Now here's where it gets exciting. What if we could PREDICT failures before they happen?"

---

### [13:00 - 17:00] Bonus — ML Anomaly Detection

**Open:** `04_bonus_ml_anomaly.py`

**Say:**
> "Same platform, same data, but now we're training ML models. No separate ML infrastructure needed."

**Run:** Feature query, then model training cell

**Highlight:**
- "Isolation Forest — unsupervised. No labeled data needed. It learns what 'normal' looks like and flags outliers."
- "MLflow — every parameter, every metric, the model itself — all tracked automatically. Full reproducibility."
- *(Show MLflow experiment UI in sidebar)*
- "These flagged vehicles have unusual combinations — high engine temp at low speed, that's a cooling system problem."

**Show:** Anomaly results table, comparison of anomaly vs normal feature averages.

**Close the ML section:**
> "One click in the UI deploys this as a real-time REST endpoint. Any system can call it."

---

### [17:00 - 18:30] Dashboard + Tie-Back

**Open:** SQL Dashboard (pre-built)

**Say:**
> "Everything we just built feeds this dashboard. Fleet managers see this — no code required. Health scores, idling costs, anomaly alerts, vehicle locations on a map."

**Show:** Quickly scroll through 3-4 panels.

**Tie-back:**
> "Now — replace 'vehicles' with 'pump stations.' Replace 'engine temperature' with 'water pressure.' Replace 'idling' with 'flow anomalies.' **Same exact pattern.** Medallion architecture works for any IoT/telemetry domain."

---

### [18:30 - 20:00] Summary + Q&A

**Say:**
> "Let me recap what we just saw in under 20 minutes:
> 1. **Auto Loader** — ingests files at any scale, handles schema evolution
> 2. **Delta Lake** — ACID transactions, MERGE for deduplication, time travel for audit
> 3. **Unity Catalog** — governance, lineage, access control
> 4. **SQL Warehouse** — business users self-serve with SQL
> 5. **MLflow** — train, track, and deploy ML models in the same platform
>
> One platform. One copy of the data. Bronze to Gold to ML. Any questions?"

---

## 🆘 Backup Plans

| Issue | Mitigation |
|-------|-----------|
| Cluster is slow to start | Pre-warm 15 min before demo. Have screenshots ready. |
| Auto Loader streaming takes too long | Use `trigger(availableNow=True)` — it batch-processes. If still slow, show pre-run results. |
| ML training takes > 2 min | Reduce data: add `.limit(500)` to feature query. Or show pre-trained MLflow run. |
| SQL Dashboard won't load | Have screenshots. Walk through queries in a notebook instead. |
| Unity Catalog not configured | Use `default` database. Mention UC is the production governance layer. |
| Someone asks about cost | "Serverless SQL warehouse: ~$0.50/hr for queries. Cluster: $2-5/hr during processing, auto-terminates." |

---

## 🎤 Common Q&A Answers

**Q: "How does this compare to Snowflake/Synapse?"**
> "Databricks is the only platform where the same engine runs ETL, SQL analytics, AND ML. No data movement between systems."

**Q: "What about real-time streaming?"**
> "Auto Loader supports continuous streaming — change `trigger(availableNow=True)` to `trigger(processingTime='10 seconds')`. Same code, real-time."

**Q: "How do you handle late-arriving data?"**
> "Delta Lake MERGE handles it natively. Late data arrives, gets upserted into the correct partition. Watermarking for streaming windows."

**Q: "What's the cost at scale?"**
> "Scales linearly. The code doesn't change. A 50-vehicle demo costs pennies. A 50,000-vehicle production pipeline uses the same notebooks with larger clusters."

**Q: "Can business users modify the pipeline?"**
> "No — that's the beauty of the medallion architecture. Engineers own Bronze/Silver. Analysts own Gold via SQL. Clear separation of concerns."

**Q: "How does this integrate with Power BI/Tableau?"**
> "Native connectors. Point Power BI at the SQL Warehouse endpoint, authenticate via AAD, query Gold tables directly. Sub-second response times."

---

## 📝 Post-Demo Follow-Up

- Share workspace link (read-only) so attendees can explore
- Offer to clone the demo with their domain data (water, energy, transit, etc.)
- Point to Databricks Academy for free certification paths
- Schedule deep-dive on specific capabilities (Delta Live Tables, Unity Catalog, Model Serving)

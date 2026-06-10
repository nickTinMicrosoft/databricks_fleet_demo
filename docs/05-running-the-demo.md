# Running the Demo End-to-End

This sequence is optimized for a fast, repeatable 15-20 minute Databricks demo.

## Pre-flight Checklist

- [ ] Cluster running (or set to auto-start)
- [ ] Unity Catalog schemas created (`fleet_demo.bronze`, `fleet_demo.silver`, `fleet_demo.gold`)
- [ ] Sample data in `/mnt/landing/fleet_telemetry/` (run the data generator and upload output)
- [ ] SQL Warehouse running (for dashboard)

## Step 1: Generate and Upload Data

```bash
cd data_generator
python generate_fleet_data.py --num-files 120
# Upload output/ folder to DBFS /mnt/landing/fleet_telemetry/
```

If you are using the DBFS shortcut approach, upload the generated folder directly through the Databricks UI after generation completes.

## Step 2: Run Notebooks in Order

Execute the notebooks in this sequence:

1. `01_bronze_ingestion.py`
2. `02_silver_transform.py`
3. `03_gold_analytics.py`
4. `04_bonus_ml_anomaly.py`

Each notebook builds on the prior layer, so keeping the order matters.

## Step 3: Open the SQL Dashboard

Open the pre-built SQL content from `dashboards/fleet_kpi_dashboard.sql` in Databricks SQL and attach it to the `fleet-demo-sql` warehouse.

## Troubleshooting Common Issues

### Table Not Found

- Confirm you created the `fleet_demo` catalog and the `bronze`, `silver`, and `gold` schemas.
- Re-run the previous notebook in sequence if an upstream table was not created yet.

### Mount or Landing Path Not Accessible

- Verify the storage path exists and the cluster has permission to read it.
- If using DBFS upload, confirm files are present under `/mnt/landing/fleet_telemetry/`.

### Cluster Terminated

- Restart the cluster and reattach the notebook session.
- For demos, set the cluster to auto-start or pre-warm it before presenting.

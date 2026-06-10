# Importing Notebooks from GitHub

Use one of the following methods to get the notebooks into your Databricks workspace.

## Method 1: Git Integration (Recommended)

1. In Databricks, go to **Workspace**.
2. Open **Repos**.
3. Select **Add Repo**.
4. Use this URL:

```text
https://github.com/nickTinMicrosoft/databricks_fleet_demo.git
```

This links the repository to Databricks and makes it easy to pull updates. The notebooks are stored in the `notebooks/` folder.

## Method 2: Manual Import

1. Go to **Workspace**.
2. Select **Import**.
3. Choose **File** and upload each `.py` file from `notebooks/`.
4. Alternatively, use URL import with raw GitHub file URLs if you prefer importing one notebook at a time.

## Method 3: Databricks CLI

```bash
databricks workspace import_dir ./notebooks /Users/<your-email>/fleet_demo
```

This is useful when you want a scriptable setup from a local checkout.

## Verify the Import

After import, confirm that all four notebooks appear in your workspace:

- `01_bronze_ingestion.py`
- `02_silver_transform.py`
- `03_gold_analytics.py`
- `04_bonus_ml_anomaly.py`

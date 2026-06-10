# Storage Mount Configuration

The fleet demo needs a landing path for raw JSON telemetry. The options below are listed from most production-aligned to fastest for a demo.

## Option A: Unity Catalog External Locations (Recommended for New Setups)

1. Create an **ADLS Gen2** storage account.
2. Create a container named `landing`.
3. Create a folder named `fleet_telemetry/`.
4. Register the storage path as an **External Location** in Unity Catalog.
5. Create an external volume:

```sql
CREATE EXTERNAL VOLUME fleet_demo.bronze.landing_volume
LOCATION 'abfss://landing@<storage-account>.dfs.core.windows.net/';
```

This is the recommended pattern for new deployments because it aligns with Unity Catalog governance and avoids legacy workspace-local mounts.

## Option B: Legacy DBFS Mount (Simpler for Demos)

1. Create an Azure Storage Account and container.
2. Retrieve an access credential, such as a storage account key or service principal.
3. Mount the path in a notebook:

```python
dbutils.fs.mount(
  source = "wasbs://landing@<storage>.blob.core.windows.net/fleet_telemetry",
  mount_point = "/mnt/landing/fleet_telemetry",
  extra_configs = {"fs.azure.account.key.<storage>.blob.core.windows.net": dbutils.secrets.get(scope="demo", key="storage-key")}
)
```

Use Databricks Secrets so credentials are never hardcoded:

```bash
databricks secrets create-scope --scope demo
databricks secrets put --scope demo --key storage-key
```

## Option C: Upload Directly to DBFS (Quickest for Demo)

```python
# In a notebook — upload from local
dbutils.fs.mkdirs("/mnt/landing/fleet_telemetry/")
# Or use Databricks UI: Data → DBFS → Upload
```

This is the fastest way to get the demo running because it avoids cloud storage configuration and mount setup.

## Recommended Approach for This Demo

- **Option C** is best when speed matters and you want the shortest path to a working demo.
- **Option A** is best when you want a production-like setup that reflects modern Databricks guidance.

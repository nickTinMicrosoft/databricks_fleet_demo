# Unity Catalog & Schema Setup

Unity Catalog is Databricks' centralized governance layer for data, AI assets, and access control. It provides consistent permissions, discoverability, and lineage across workspaces so teams can manage Bronze, Silver, and Gold assets with a shared security model.

## Step 1: Create a Metastore

If your Azure region does not already have a Unity Catalog metastore assigned, create one first:

1. Open **Admin Console**.
2. Go to **Metastore**.
3. Select **Create**.
4. Suggested name: `metastore-eastus2`
5. Create or select an **ADLS Gen2** storage account and container for the metastore root storage.
6. Assign the metastore to the demo workspace.

Use a dedicated storage location for catalog metadata and managed storage so governance is cleanly separated from raw landing zones.

## Step 2: Create a Catalog

Create the catalog in a SQL editor or notebook:

```sql
CREATE CATALOG IF NOT EXISTS fleet_demo;
```

You can also create the same catalog in **Catalog Explorer** through the UI if you prefer a point-and-click setup.

## Step 3: Create Schemas

Run the following commands:

```sql
USE CATALOG fleet_demo;
CREATE SCHEMA IF NOT EXISTS bronze COMMENT 'Raw ingested data';
CREATE SCHEMA IF NOT EXISTS silver COMMENT 'Cleaned and validated data';
CREATE SCHEMA IF NOT EXISTS gold COMMENT 'Business-ready aggregations';
```

## Step 4: Verify

Confirm the schemas exist:

```sql
SHOW SCHEMAS IN fleet_demo;
```

## Permissions Notes

At minimum, the demo presenter or engineering account needs permission to use the catalog, create objects in the schemas, and read/write underlying storage. A simple starting point is:

```sql
GRANT USE CATALOG ON CATALOG fleet_demo TO `demo-users`;
GRANT USE SCHEMA, CREATE TABLE, CREATE VIEW ON SCHEMA fleet_demo.bronze TO `demo-users`;
GRANT USE SCHEMA, CREATE TABLE, CREATE VIEW ON SCHEMA fleet_demo.silver TO `demo-users`;
GRANT USE SCHEMA, CREATE TABLE, CREATE VIEW ON SCHEMA fleet_demo.gold TO `demo-users`;
```

For a broader audience, grant read-only access to Gold objects and keep write access limited to the demo owner or engineering group.

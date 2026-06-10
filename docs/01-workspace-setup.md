# Workspace & Compute Setup

This guide covers the minimum Azure and Databricks setup needed to run the fleet demo in a clean workspace with low demo cost.

## Prerequisites

- Azure subscription with quota available for Databricks and supporting resources
- Contributor role on the target subscription or resource group
- Permission to create Azure Databricks workspaces, clusters, and SQL warehouses
- A Databricks Premium workspace if you plan to use Unity Catalog

## How the Workspace Was Created

You can create the workspace through the Azure portal or Azure CLI. The following command is a good reference pattern for a new Azure Databricks workspace:

```bash
az databricks workspace create \
  --resource-group <resource-group> \
  --name <workspace-name> \
  --location eastus2 \
  --sku premium
```

After deployment completes, open the workspace URL from the Azure portal and sign in with your Microsoft Entra ID account.

## Creating a Compute Cluster

1. In Databricks, go to **Compute**.
2. Select **Create Cluster**.
3. Use the following settings:
   - **Name:** `fleet-demo-cluster`
   - **Runtime:** `14.3 LTS ML` (includes MLflow, scikit-learn, pandas, and common ML/data packages)
   - **Node type:** `Standard_DS3_v2` (or the closest available equivalent in your region)
   - **Workers:** `1` for the demo; use autoscale `1-2` for slightly larger data volumes
   - **Auto-termination:** `30 minutes`
   - **Tags:** `purpose=demo`
4. Create and start the cluster.

For live demos, pre-warm the cluster a few minutes before presenting to avoid startup delays.

## Creating a SQL Warehouse

1. Go to **SQL Warehouses**.
2. Select **Create**.
3. Use the following settings:
   - **Name:** `fleet-demo-sql`
   - **Size:** `2X-Small`
   - **Auto-stop:** `10 minutes`
4. Start the warehouse before opening the dashboard.

The 2X-Small size is usually the most cost-effective choice for a lightweight demo dashboard.

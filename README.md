# Databricks Fleet IoT Demo — Medallion Architecture

![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-blue)
![Databricks Runtime 14.3+](https://img.shields.io/badge/Databricks_Runtime-14.3%2B-orange)
![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)

A polished 15-20 minute Databricks demo that walks through a full Medallion Architecture pipeline for fleet IoT telemetry: raw ingestion in Bronze, quality and enrichment in Silver, business KPIs in Gold, and anomaly detection with MLflow.

## What This Is

This project is designed for customer demos, internal enablement, and solution accelerators where you need a realistic end-to-end story instead of isolated notebook fragments. It includes a local data generator, four Databricks notebooks, SQL dashboard queries, and setup documentation so you can stand up the scenario quickly and explain how Databricks brings data engineering, analytics, governance, and machine learning together in one platform.

## Architecture

```text
Local JSON Generator / Landing Files
                |
                v
        Bronze (Auto Loader)
                |
                v
     Silver (clean + dedupe + enrich)
                |
                v
     Gold (KPIs + business aggregates)
            /                 \
           v                   v
 SQL Dashboard / BI      MLflow Anomaly Detection
```

## Quick Start

1. **Clone the repo**
   ```bash
   git clone https://github.com/nickTinMicrosoft/databricks_fleet_demo.git
   cd databricks_fleet_demo
   ```
2. **Generate sample fleet telemetry**
   ```bash
   cd data_generator
   python generate_fleet_data.py --num-files 120
   ```
3. **Import notebooks into Databricks and run the demo**
   - Import the `notebooks/` folder into your workspace or Databricks Repos.
   - Upload generated data to `/mnt/landing/fleet_telemetry/`.
   - Execute notebooks `01` through `04` in order.

See the setup guides in [`docs/`](docs/) for full workspace, Unity Catalog, storage, and run instructions.

## File Structure

```text
databricks_fleet_demo/
├── LICENSE
├── README.md
├── dashboards/
│   └── fleet_kpi_dashboard.sql
├── data_generator/
│   └── generate_fleet_data.py
├── docs/
│   ├── 01-workspace-setup.md
│   ├── 02-unity-catalog-setup.md
│   ├── 03-storage-mount.md
│   ├── 04-importing-notebooks.md
│   ├── 05-running-the-demo.md
│   └── presenter_guide.md
└── notebooks/
    ├── 01_bronze_ingestion.py
    ├── 02_silver_transform.py
    ├── 03_gold_analytics.py
    └── 04_bonus_ml_anomaly.py
```

## Documentation

- [Workspace & Compute Setup](docs/01-workspace-setup.md)
- [Unity Catalog & Schema Setup](docs/02-unity-catalog-setup.md)
- [Storage Mount Configuration](docs/03-storage-mount.md)
- [Importing Notebooks from GitHub](docs/04-importing-notebooks.md)
- [Running the Demo End-to-End](docs/05-running-the-demo.md)
- [Presenter Guide](docs/presenter_guide.md)

## Demo Flow

| Notebook | Typical Duration | Capability Highlighted |
|---|---:|---|
| `01_bronze_ingestion.py` | 3-4 min | Auto Loader ingestion into Delta Bronze |
| `02_silver_transform.py` | 4-5 min | Data quality, enrichment, Delta `MERGE`, time travel |
| `03_gold_analytics.py` | 3-4 min | Gold KPI tables for analysts and dashboards |
| `04_bonus_ml_anomaly.py` | 4-6 min | MLflow tracking and anomaly detection |

## Customization Notes

The pattern is intentionally reusable. Swap fleet telemetry for water, energy, manufacturing, or transit data and keep the same Bronze → Silver → Gold flow, governance model, and dashboarding story. In most cases, only the generated fields, domain logic, and KPI calculations need to change.

## License

MIT

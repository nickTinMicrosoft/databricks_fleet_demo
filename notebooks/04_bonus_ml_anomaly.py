# Databricks notebook source

# COMMAND ----------

# MAGIC %md
# MAGIC # 🤖 Bonus: ML Anomaly Detection with MLflow
# MAGIC 
# MAGIC ## 🔥 Killer Capability: MLflow Experiment Tracking + Model Registry
# MAGIC - **Experiment Tracking:** Every parameter, metric, and artifact logged automatically
# MAGIC - **Model Registry:** Version models, stage them (dev → staging → prod), one-click deploy
# MAGIC - **Serving:** Deploy to real-time endpoint with a single click — no infra to manage
# MAGIC 
# MAGIC **What you're seeing:** We train an Isolation Forest to detect anomalous vehicle behavior
# MAGIC (e.g., unusual engine temp + speed combinations that suggest mechanical failure).

# COMMAND ----------

# MAGIC %md
# MAGIC ### Step 1: Query Silver for Engine Metrics (Feature Engineering)

# COMMAND ----------

import pandas as pd
import numpy as np

# Pull last 24 hours of telemetry from Silver — these are our ML features
feature_df = spark.sql("""
    SELECT 
        vehicle_id,
        speed_mph,
        engine_temp_f,
        fuel_level_pct,
        tire_pressure_psi,
        battery_voltage,
        idle_minutes,
        odometer_miles,
        event_timestamp
    FROM fleet_demo.silver.fleet_telemetry
    WHERE event_date = (SELECT MAX(event_date) FROM fleet_demo.silver.fleet_telemetry)
""").toPandas()

print(f"✅ Loaded {len(feature_df)} readings for ML training")
print(f"   Vehicles: {feature_df['vehicle_id'].nunique()}")
print(f"   Features: speed, engine_temp, fuel, tire_pressure, battery, idle_minutes")

# COMMAND ----------

# MAGIC %md
# MAGIC ### Step 2: Train Isolation Forest with MLflow Tracking
# MAGIC 
# MAGIC Isolation Forest is perfect for anomaly detection:
# MAGIC - Unsupervised — no labeled data needed
# MAGIC - Fast to train on tabular data
# MAGIC - Returns anomaly scores (-1 = anomaly, 1 = normal)

# COMMAND ----------

import mlflow
import mlflow.sklearn
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import classification_report

# Define features for anomaly detection
FEATURE_COLS = [
    "speed_mph", "engine_temp_f", "fuel_level_pct",
    "tire_pressure_psi", "battery_voltage", "idle_minutes"
]

# Prepare feature matrix
X = feature_df[FEATURE_COLS].fillna(0)

# Scale features — important for distance-based algorithms
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# COMMAND ----------

# Train with MLflow experiment tracking
# Every parameter, metric, and the model itself gets logged automatically

mlflow.set_experiment("/Shared/fleet_demo/anomaly_detection")

with mlflow.start_run(run_name="fleet_isolation_forest_v1") as run:
    
    # Hyperparameters
    contamination = 0.05  # Expect ~5% anomalies
    n_estimators = 100
    random_state = 42
    
    # Log parameters
    mlflow.log_param("model_type", "IsolationForest")
    mlflow.log_param("contamination", contamination)
    mlflow.log_param("n_estimators", n_estimators)
    mlflow.log_param("n_features", len(FEATURE_COLS))
    mlflow.log_param("n_samples", len(X))
    mlflow.log_param("feature_columns", FEATURE_COLS)
    
    # Train model
    model = IsolationForest(
        contamination=contamination,
        n_estimators=n_estimators,
        random_state=random_state,
        n_jobs=-1
    )
    model.fit(X_scaled)
    
    # Predict: -1 = anomaly, 1 = normal
    predictions = model.predict(X_scaled)
    anomaly_scores = model.decision_function(X_scaled)
    
    # Calculate metrics
    n_anomalies = (predictions == -1).sum()
    anomaly_rate = n_anomalies / len(predictions)
    avg_anomaly_score = anomaly_scores[predictions == -1].mean() if n_anomalies > 0 else 0
    
    # Log metrics
    mlflow.log_metric("n_anomalies_detected", n_anomalies)
    mlflow.log_metric("anomaly_rate", anomaly_rate)
    mlflow.log_metric("avg_anomaly_score", avg_anomaly_score)
    mlflow.log_metric("total_samples", len(predictions))
    
    # Log the model + scaler as artifacts
    mlflow.sklearn.log_model(model, "isolation_forest_model")
    mlflow.sklearn.log_model(scaler, "feature_scaler")
    
    print(f"✅ Model trained and logged to MLflow!")
    print(f"   Run ID: {run.info.run_id}")
    print(f"   Anomalies detected: {n_anomalies} ({anomaly_rate:.1%})")
    print(f"   Avg anomaly score: {avg_anomaly_score:.4f}")

# COMMAND ----------

# MAGIC %md
# MAGIC ### Step 3: Score Data and Flag Anomalies

# COMMAND ----------

# Add predictions back to dataframe
feature_df["anomaly_prediction"] = predictions
feature_df["anomaly_score"] = anomaly_scores
feature_df["is_anomaly"] = predictions == -1

# Show the anomalies — these are vehicles behaving unusually
anomalies_df = feature_df[feature_df["is_anomaly"]].sort_values("anomaly_score")

print(f"\n🚨 Anomalous Readings ({len(anomalies_df)} detected):")
print("=" * 80)

# Convert to Spark for display
anomalies_spark = spark.createDataFrame(
    anomalies_df[["vehicle_id", "speed_mph", "engine_temp_f", "fuel_level_pct", 
                  "battery_voltage", "idle_minutes", "anomaly_score"]]
    .head(20)
)
display(anomalies_spark)

# COMMAND ----------

# MAGIC %md
# MAGIC ### Step 4: What Makes These Anomalous?
# MAGIC Let's look at the feature distributions for anomalies vs. normal readings.

# COMMAND ----------

# Compare anomalies vs normal — which features are driving the detection?
comparison = feature_df.groupby("is_anomaly")[FEATURE_COLS].mean().round(2)
comparison.index = ["Normal", "Anomaly"]
display(spark.createDataFrame(comparison.reset_index().rename(columns={"index": "category"})))

# COMMAND ----------

# MAGIC %md
# MAGIC ### 🚀 Production Deployment (One-Click!)
# MAGIC 
# MAGIC In Databricks, deploying this model to a real-time endpoint is literally:
# MAGIC 1. Register model in Unity Catalog → `mlflow.register_model()`
# MAGIC 2. Click "Serve this model" in the UI
# MAGIC 3. Get a REST endpoint — any system can call it
# MAGIC 
# MAGIC ```python
# MAGIC # Register for production deployment
# MAGIC model_uri = f"runs:/{run.info.run_id}/isolation_forest_model"
# MAGIC mlflow.register_model(model_uri, "fleet_demo.models.anomaly_detector")
# MAGIC ```

# COMMAND ----------

# Register the model (uncomment in live demo if Model Registry is configured)
# model_uri = f"runs:/{run.info.run_id}/isolation_forest_model"
# mlflow.register_model(model_uri, "fleet_demo.models.anomaly_detector")
# print("✅ Model registered — ready for serving endpoint deployment!")

# COMMAND ----------

# MAGIC %md
# MAGIC ### 💡 Key Takeaways for ML
# MAGIC 
# MAGIC | Feature | Benefit |
# MAGIC |---------|---------|
# MAGIC | MLflow Tracking | Full reproducibility — every experiment logged |
# MAGIC | Model Registry | Version control for ML models (like Git for models) |
# MAGIC | One-Click Serving | Real-time REST endpoint — no DevOps needed |
# MAGIC | Isolation Forest | Unsupervised — no labeled anomaly data required |
# MAGIC | Delta + ML | Train on fresh data every run — always up to date |
# MAGIC 
# MAGIC **💰 Business Value:** Catch mechanical failures BEFORE they happen.
# MAGIC A single prevented breakdown saves $5,000-$15,000 in towing + repairs + downtime.

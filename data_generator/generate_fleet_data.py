"""
Fleet Vehicle Telemetry Data Generator
=======================================
Generates realistic JSON files simulating IoT telemetry from a fleet of 50 vehicles.
Each file contains 5-10 readings from random vehicles, suitable for streaming ingestion demos.

Usage:
    python generate_fleet_data.py --output-dir ./output/fleet_telemetry/ --num-files 120
"""

import argparse
import json
import os
import random
import uuid
from datetime import datetime, timedelta, timezone

# --- Fleet Configuration ---
NUM_VEHICLES = 50
VEHICLE_IDS = [f"VH-{i:03d}" for i in range(1, NUM_VEHICLES + 1)]
VEHICLE_TYPES = ["utility_truck", "sedan", "van", "pickup"]
DRIVER_IDS = [f"DRV-{i}" for i in range(100, 150)]

# Assign consistent vehicle type and driver to each vehicle
VEHICLE_REGISTRY = {
    vid: {
        "vehicle_type": VEHICLE_TYPES[i % len(VEHICLE_TYPES)],
        "driver_id": DRIVER_IDS[i],
    }
    for i, vid in enumerate(VEHICLE_IDS)
}

# --- Telemetry Ranges ---
SPEED_RANGE = (0, 75)
FUEL_RANGE = (5.0, 100.0)
ENGINE_TEMP_NORMAL = (180.0, 250.0)
ENGINE_TEMP_HOT = (260.0, 290.0)  # ~5% overheating scenarios
TIRE_PRESSURE_RANGE = (25.0, 38.0)
BATTERY_VOLTAGE_RANGE = (11.5, 14.5)
ODOMETER_RANGE = (5000, 120000)

# Diagnostic trouble codes (DTCs) — ~5% of readings
DIAGNOSTIC_CODES = ["P0300", "P0171", "P0420", "P0128", "P0562"]
DTC_PROBABILITY = 0.05

# Idle probability — ~8% of readings
IDLE_PROBABILITY = 0.08
IDLE_MINUTES_RANGE = (1, 45)

# --- Geographic bounding box (DC metro area) ---
LAT_RANGE = (38.75, 39.05)
LON_RANGE = (-77.20, -76.90)


def generate_single_reading(vehicle_id: str, timestamp: datetime) -> dict:
    """Generate one telemetry reading for a given vehicle at a given time."""
    vehicle_info = VEHICLE_REGISTRY[vehicle_id]

    # Engine temperature — 5% chance of running hot
    if random.random() < 0.05:
        engine_temp = round(random.uniform(*ENGINE_TEMP_HOT), 1)
    else:
        engine_temp = round(random.uniform(*ENGINE_TEMP_NORMAL), 1)

    # Diagnostic code — 5% chance
    diagnostic_code = None
    if random.random() < DTC_PROBABILITY:
        diagnostic_code = random.choice(DIAGNOSTIC_CODES)

    # Idle minutes — 8% chance
    idle_minutes = 0
    speed = round(random.uniform(*SPEED_RANGE), 1)
    if random.random() < IDLE_PROBABILITY:
        idle_minutes = random.randint(*IDLE_MINUTES_RANGE)
        speed = 0.0  # Vehicle is idling, speed must be 0

    return {
        "vehicle_id": vehicle_id,
        "vehicle_type": vehicle_info["vehicle_type"],
        "driver_id": vehicle_info["driver_id"],
        "latitude": round(random.uniform(*LAT_RANGE), 6),
        "longitude": round(random.uniform(*LON_RANGE), 6),
        "speed_mph": speed,
        "fuel_level_pct": round(random.uniform(*FUEL_RANGE), 1),
        "engine_temp_f": engine_temp,
        "odometer_miles": random.randint(*ODOMETER_RANGE),
        "tire_pressure_psi": round(random.uniform(*TIRE_PRESSURE_RANGE), 1),
        "battery_voltage": round(random.uniform(*BATTERY_VOLTAGE_RANGE), 1),
        "diagnostic_code": diagnostic_code,
        "idle_minutes": idle_minutes,
        "timestamp": timestamp.strftime("%Y-%m-%dT%H:%M:%SZ"),
    }


def generate_file(file_index: int, base_time: datetime) -> list:
    """Generate a single JSON file with 5-10 readings from random vehicles."""
    num_readings = random.randint(5, 10)
    readings = []

    for j in range(num_readings):
        vehicle_id = random.choice(VEHICLE_IDS)
        # Each file represents a 30-second batch offset from base_time
        offset_seconds = (file_index * 30) + (j * 3)
        ts = base_time + timedelta(seconds=offset_seconds)
        readings.append(generate_single_reading(vehicle_id, ts))

    return readings


def main():
    parser = argparse.ArgumentParser(
        description="Generate fleet vehicle telemetry JSON files for Databricks demo."
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default="./output/fleet_telemetry/",
        help="Directory to write generated JSON files (default: ./output/fleet_telemetry/)",
    )
    parser.add_argument(
        "--num-files",
        type=int,
        default=120,
        help="Number of JSON files to generate (default: 120)",
    )
    args = parser.parse_args()

    output_dir = args.output_dir
    num_files = args.num_files

    # Create output directory
    os.makedirs(output_dir, exist_ok=True)

    # Base time: start of the demo day at 06:00 UTC
    base_time = datetime(2026, 6, 10, 6, 0, 0, tzinfo=timezone.utc)

    total_readings = 0

    print("Fleet Telemetry Generator")
    print(f"   Vehicles: {NUM_VEHICLES} (VH-001 to VH-050)")
    print(f"   Output:   {os.path.abspath(output_dir)}")
    print(f"   Files:    {num_files}")
    print(f"   Date:     {base_time.strftime('%Y-%m-%d')}")
    print()

    for i in range(num_files):
        readings = generate_file(i, base_time)
        total_readings += len(readings)

        filename = f"fleet_batch_{i:04d}_{uuid.uuid4().hex[:8]}.json"
        filepath = os.path.join(output_dir, filename)

        with open(filepath, "w") as f:
            json.dump(readings, f, indent=2)

        if (i + 1) % 20 == 0:
            print(f"   [ok] Generated {i + 1}/{num_files} files...")

    print()
    print(f"Done! Generated {num_files} files with {total_readings} total readings.")
    print(f"   Average readings per file: {total_readings / num_files:.1f}")
    print(f"   Output directory: {os.path.abspath(output_dir)}")


if __name__ == "__main__":
    main()

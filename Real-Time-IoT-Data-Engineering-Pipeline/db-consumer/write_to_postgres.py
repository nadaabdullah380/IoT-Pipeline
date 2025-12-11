"""
The provided Python script is a consumer that reads messages from a Kafka topic, validates sensor
data, derives anomaly flags and alert levels, assigns regions, and inserts the processed data into a
PostgreSQL database.
"""

import json
import time
from datetime import datetime
import psycopg2
from kafka import KafkaConsumer
from kafka.errors import NoBrokersAvailable


# Region assignment (existing)
def assign_region(device_id):
    num = int(device_id.split("-")[1])
    return "north" if num <= 5 else "south"


#  Validation logic
def validate_reading(data):
    """Return False if reading is out of acceptable physical bounds."""
    if not (-30 <= float(data["temperature"]) <= 80):
        return False
    if not (0 <= float(data["humidity"]) <= 100):
        return False
    if not (0 <= float(data["battery"]) <= 100):
        return False
    return True


# Derive anomaly flags + alert level
def derive_alerts(data):
    temp = float(data["temperature"])
    battery = float(data["battery"])

    overheat = temp > 35
    low_battery = battery < 20

    # Alert classification
    if overheat and low_battery:
        level = "critical"
    elif overheat:
        level = "high"
    elif low_battery:
        level = "medium"
    else:
        level = "normal"

    return overheat, low_battery, level


# Kafka connection

for _ in range(10):
    try:
        consumer = KafkaConsumer(
            "iot-sensor-processed",
            bootstrap_servers="kafka:9092",
            value_deserializer=lambda m: json.loads(m.decode("utf-8")),
            group_id="db-writer",
        )
        print("Connected to Kafka")
        break
    except NoBrokersAvailable:
        print("Kafka not ready, retrying in 5s...")
        time.sleep(5)
else:
    raise RuntimeError("Kafka unavailable after 10 attempts.")


# Postgres connection (Docker)

for _ in range(10):
    try:
        conn = psycopg2.connect(
            dbname="iot",
            user="iot_user",
            password="iot_pass",
            host="postgres",
            port="5432",
        )
        cursor = conn.cursor()
        print("Connected to PostgreSQL")
        break
    except psycopg2.OperationalError as e:
        print(f"Postgres not ready, retrying… {e}")
        time.sleep(5)
else:
    raise RuntimeError("PostgreSQL unavailable.")


print("Enhanced Database Consumer is running...")


# Main loop

try:
    for msg in consumer:
        data = msg.value

        # Add region if missing

        if "region" not in data:
            data["region"] = assign_region(data["device_id"])

        #  Validation

        if not validate_reading(data):
            print(f"Invalid reading skipped: {data}")
            continue

        #  Derived anomaly flags
        overheat, low_battery, alert_level = derive_alerts(data)

        # Insert into Postgres
        try:
            cursor.execute(
                """
                INSERT INTO sensor_readings
                (device_id, temperature, humidity, battery, status, region, 
                 timestamp, overheat, low_battery, alert_level)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    data["device_id"],
                    float(data["temperature"]),
                    float(data["humidity"]),
                    float(data["battery"]),
                    data["status"],
                    data["region"],
                    datetime.fromisoformat(data["timestamp"]),
                    overheat,
                    low_battery,
                    alert_level,
                ),
            )
            conn.commit()
            print(f"Inserted → {data} | Alerts: {alert_level}")

        except Exception as e:
            print(f"Insert error: {e}")
            conn.rollback()

except KeyboardInterrupt:
    print("Stopped manually.")

finally:
    cursor.close()
    conn.close()
    print("DB connection closed.")
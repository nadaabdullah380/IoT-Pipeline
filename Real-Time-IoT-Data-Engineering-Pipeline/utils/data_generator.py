"""
    The function `generate_sensor_data` creates a dictionary with random sensor data including device
    ID, temperature, humidity, battery level, status, region, and timestamp.
    :return: The `generate_sensor_data` function returns a dictionary containing randomly generated
    sensor data. The dictionary includes keys such as "device_id", "temperature", "humidity", "battery",
    "status", "region", and "timestamp". The values for these keys are randomly generated using the
    `random` module and the current timestamp is obtained using `datetime.utcnow().isoformat()`.
"""
import random
from datetime import datetime

def generate_sensor_data():
    return {
        "device_id": f"sensor-{random.randint(1, 10):02d}",
        "temperature": round(random.uniform(15, 40), 2),
        "humidity": round(random.uniform(20, 90), 2),
        "battery": round(random.uniform(10, 100), 1),
        "status": random.choice(["active", "idle", "error"]),
        "region": random.choice(["north", "south", "east", "west"]),  
        "timestamp": datetime.utcnow().isoformat()
    }

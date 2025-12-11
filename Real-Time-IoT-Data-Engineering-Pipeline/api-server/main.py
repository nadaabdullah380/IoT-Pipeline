"""
    The code establishes a WebSocket connection in a FastAPI application to stream data from a Kafka
    topic to clients in real-time.
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from kafka import KafkaConsumer
from kafka.errors import NoBrokersAvailable
import json
import os
import asyncio
import time

app = FastAPI()

KAFKA_TOPIC = "iot-sensor-processed"
KAFKA_BROKER = os.getenv("KAFKA_BROKER", "kafka:9092")


@app.websocket("/ws/sensor-stream")
async def stream_data(websocket: WebSocket):
    await websocket.accept()
    print("✅ WebSocket client connected")
    
    # Retry Kafka connection
    consumer = None
    for attempt in range(10):
        try:
            consumer = KafkaConsumer(
                KAFKA_TOPIC,
                bootstrap_servers=KAFKA_BROKER,
                value_deserializer=lambda m: json.loads(m.decode("utf-8")),
                group_id="websocket-client",
                auto_offset_reset='latest',
                session_timeout_ms=6000,
                request_timeout_ms=30000,
            )
            print("✅ Kafka consumer connected for WebSocket")
            break
        except NoBrokersAvailable:
            print(f"⏳ Kafka not ready (attempt {attempt+1}/10), retrying in 5s...")
            await asyncio.sleep(5)
    else:
        await websocket.send_json({"error": "Failed to connect to Kafka"})
        await websocket.close()
        return
    
    try:
        for msg in consumer:
            try:
                await websocket.send_json(msg.value)
                print(f"📤 Sent to WebSocket: {msg.value['device_id']}")
            except Exception as e:
                print(f"❌ Send error: {e}")
                break
                
    except WebSocketDisconnect:
        print("❌ WebSocket client disconnected")
    except Exception as e:
        print(f"❌ WebSocket error: {e}")
    finally:
        if consumer:
            consumer.close()
        print("🔌 WebSocket connection closed")
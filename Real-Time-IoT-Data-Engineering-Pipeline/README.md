# 📡 A Real-Time IoT Data Engineering Pipeline

A production-grade real-time IoT data pipeline that simulates sensor data, processes streams in real-time, stores results in PostgreSQL, serves live data via WebSocket API, and visualizes metrics on an interactive dashboard. Built with Apache Kafka, PostgreSQL, FastAPI, Streamlit, and fully containerized with Docker.

## 🎯 Project Motive

In today's connected world, IoT devices generate massive volumes of sensor data every second. Organizations need robust, scalable real-time pipelines to ingest, process, store, and act on this data with minimal latency. SmartStream demonstrates a complete end-to-end solution for building production-ready real-time data pipelines using industry-standard tools.

## ❓ Problem / Research Question

**How can we build a scalable, fault-tolerant, and maintainable real-time data pipeline that ingests IoT sensor data, processes it in real-time with alert classification, persists it durably, and provides live visualization with sub-5-second end-to-end latency?**

## 🧱 Architecture

```
TIER 1: DATA GENERATION
   Simulated IoT Sensors (10 devices)
   └─ Temperature, Battery, Location, Timestamp
      │
      ├─ Produce ──────────────────────────────────┐
      │                                             ▼
TIER 2: MESSAGE BROKER (Apache Kafka + Zookeeper)
   Topics: iot-sensor-raw | iot-sensor-processed
      │
      ├─ Consume ──────────────────────┐
      │                                 ▼
TIER 3: STREAM PROCESSING
   - Parse JSON messages
   - Calculate alert classification
   - Transform and enrich data
      │
      ├─ Insert ──────────────────────────┐
      │                                    ▼
TIER 4: PERSISTENT STORAGE (PostgreSQL)
   - ACID transactions
   - Time-series data table (sensor_readings)
   - Indexed for fast queries
      │
      ├─ Query ──────────┐
      │                  ▼
TIER 5A: API LAYER          TIER 5B: VISUALIZATION
   FastAPI WebSocket         Streamlit Dashboard
   ws://localhost:8000       http://localhost:8501
   Real-time streams         Live charts & alerts
```

## 🛠️ Tools & Technologies Used

| Component            | Technology              | Purpose                                |
| -------------------- | ----------------------- | -------------------------------------- |
| **Data Generator**   | Python 3.11             | Simulates realistic IoT sensor data    |
| **Message Broker**   | Apache Kafka 7.5.0      | Real-time event streaming & durability |
| **Stream Consumer**  | Python + kafka-python   | Consumes and processes Kafka messages  |
| **Database**         | PostgreSQL 15           | ACID-compliant persistent storage      |
| **API Server**       | FastAPI + Uvicorn       | Real-time WebSocket for live data      |
| **Dashboard**        | Streamlit               | Interactive visualization & monitoring |
| **Containerization** | Docker + Docker Compose | Multi-container orchestration          |

## 📁 Project Structure

```
SmartStream-A-Real-Time-IoT-Data-Engineering-Pipeline/
│
├── docker-compose.yml                  # Multi-container orchestration
├── requirements.txt                    # Python dependencies
├── init.sql                            # PostgreSQL schema initialization
├── README.md                           # This file
│
├── utils/
│   └── data_generator.py               # Simulates IoT sensor data
│                                       # 10 devices, 1 msg/sec
│                                       # Outputs: device_id, timestamp,
│                                       #          temperature, battery_level
│
├── kafka-producer/
│   ├── producer.py                     # Sends data to iot-sensor-raw topic
│   └── Dockerfile                      # Container image
│
├── db-consumer/
│   ├── write_to_postgres.py            # Kafka consumer → PostgreSQL writer
│   │                                   # Processes messages, calculates alerts
│   └── Dockerfile                      # Container image
│
├── api-server/
│   ├── main.py                         # FastAPI WebSocket server
│   │                                   # Port: 8000
│   │                                   # Endpoint: /ws/sensor-stream
│   └── Dockerfile                      # Container image
│
├── dashboard/
│   ├── app.py                          # Streamlit interactive dashboard
│   │                                   # Port: 8501
│   │                                   # Features: Live charts, alerts
│   └── Dockerfile                      # Container image
│
└── generate_final_architecture.py      # Generates architecture diagrams
```

## 📦 What's Built (Component Breakdown)

### ✅ TIER 1: Data Generator

- **File:** `utils/data_generator.py`
- **Functionality:** Simulates 10 IoT devices generating sensor data
- **Output:** JSON with device_id, temperature, battery_level, location, timestamp
- **Frequency:** 1 message per second per device = 10 msg/sec total

### ✅ TIER 2: Apache Kafka

- **Broker:** Kafka 7.5.0 + Zookeeper
- **Topics:**
  - `iot-sensor-raw` - Raw unprocessed messages from generator
  - `iot-sensor-processed` - Enriched, alert-classified messages
- **Retention:** 24 hours (configurable)
- **Partitions:** 3 (for scalability)

### ✅ TIER 3: Stream Consumer

- **File:** `db-consumer/write_to_postgres.py`
- **Functionality:**
  - Subscribes to `iot-sensor-raw` topic
  - Parses JSON messages
  - **Alert Classification Logic:**
    - **CRITICAL:** Temperature ≥ 35°C AND Battery ≤ 20%
    - **HIGH:** Temperature ≥ 35°C OR Battery ≤ 20%
    - **MEDIUM:** Battery between 20-30%
    - **NORMAL:** All conditions normal
  - Inserts processed records into PostgreSQL

### ✅ TIER 4: PostgreSQL Database

- **Port:** 5432
- **Credentials:** user: `iot_user` | password: `iot_pass`
- **Database:** `iot_db`
- **Table:** `sensor_readings`
  ```sql
  CREATE TABLE sensor_readings (
    id BIGSERIAL PRIMARY KEY,
    device_id VARCHAR(50),
    timestamp TIMESTAMPTZ,
    temperature FLOAT,
    battery_level FLOAT,
    location VARCHAR(100),
    alert_level VARCHAR(20),
    created_at TIMESTAMPTZ DEFAULT NOW()
  );
  CREATE INDEX idx_timestamp ON sensor_readings(timestamp DESC);
  CREATE INDEX idx_alert ON sensor_readings(alert_level);
  ```
- **Capacity:** ~36,000 records/hour = 864,000/day

### ✅ TIER 5A: FastAPI WebSocket API

- **File:** `api-server/main.py`
- **Port:** 8000
- **Endpoint:** `ws://localhost:8000/ws/sensor-stream`
- **Functionality:** Real-time bidirectional communication with clients
- **Features:**
  - WebSocket connection pooling
  - JSON message serialization
  - Automatic reconnection handling
  - Broadcasting to multiple clients

### ✅ TIER 5B: Streamlit Dashboard

- **File:** `dashboard/app.py`
- **Port:** 8501
- **Features:**
  - Live temperature chart (real-time)
  - Battery level monitoring
  - Alert status indicators
  - Device status table
  - Auto-refresh every 3 seconds
- **Data Source:** Queries PostgreSQL directly

## 📊 System Metrics & Performance

| Metric                 | Value                      |
| ---------------------- | -------------------------- |
| **Devices**            | 10 (scalable to 1000+)     |
| **Message Frequency**  | 1 msg/sec per device       |
| **Total Throughput**   | 10 msg/sec = ~5 KB/sec     |
| **Daily Volume**       | 864,000 messages (~432 MB) |
| **End-to-End Latency** | 4-5 seconds                |
| **Database Retention** | 24 hours                   |
| **API Response Time**  | <100 ms                    |
| **Dashboard Refresh**  | 3 seconds                  |

## 🚀 Getting Started

### Prerequisites

- Docker & Docker Compose installed
- Python 3.11+
- 4GB RAM minimum

### Quick Start

```bash
# Clone the repository
git clone https://github.com/NazmulHasanNihal/SmartStream-A-Real-Time-IoT-Data-Engineering-Pipeline.git
cd SmartStream-A-Real-Time-IoT-Data-Engineering-Pipeline

# Start all services
docker-compose up --build

# Wait for services to be ready (~30 seconds)
```

### Access Points

| Service           | URL                                  |
| ----------------- | ------------------------------------ |
| **Dashboard**     | http://localhost:8501                |
| **WebSocket API** | ws://localhost:8000/ws/sensor-stream |
| **PostgreSQL**    | localhost:5432 (credentials above)   |
| **Kafka Broker**  | localhost:9092                       |

## 📋 Requirements

```
kafka-python==2.0.2
psycopg2-binary==2.9.9
sqlalchemy==2.0.23
fastapi==0.104.1
uvicorn==0.24.0
streamlit==1.29.0
pandas==2.1.3
altair==5.1.2
python-dotenv==1.0.0
```

## 🔧 Installation

### Using Docker Compose (Recommended)

```bash
docker-compose up --build
```

### Manual Setup (Development)

```bash
# Install Python dependencies
pip install -r requirements.txt

# Start services individually in separate terminals:

# Terminal 1: Kafka (requires Docker)
docker run --rm -d -p 9092:9092 -p 29092:29092 confluentinc/cp-kafka:7.5.0

# Terminal 2: PostgreSQL (requires Docker)
docker run --rm -d -p 5432:5432 -e POSTGRES_PASSWORD=iot_pass postgres:15

# Terminal 3: Data Generator
python utils/data_generator.py

# Terminal 4: Kafka Producer
python kafka-producer/producer.py

# Terminal 5: DB Consumer
python db-consumer/write_to_postgres.py

# Terminal 6: FastAPI Server
uvicorn api-server.main:app --host 0.0.0.0 --port 8000

# Terminal 7: Streamlit Dashboard
streamlit run dashboard/app.py --server.port 8501
```

## 💡 Configuration

Edit `docker-compose.yml` to customize:

- Number of devices: Modify `DEVICE_COUNT` in data generator
- Message frequency: Adjust `INTERVAL_SECONDS` in producer
- Alert thresholds: Edit `db-consumer/write_to_postgres.py`
- Dashboard refresh rate: Modify `streamlit_config.toml`

## 🧠 Key Learnings & Skills Demonstrated

✅ **Real-Time Data Engineering**

- End-to-end pipeline design
- Sub-5-second latency optimization
- Stream processing logic

✅ **Message Broker Architecture**

- Kafka topic design
- Producer/consumer patterns
- Partition strategies

✅ **Database Design**

- PostgreSQL ACID compliance
- Time-series data optimization
- Index strategies for time-based queries

✅ **API Engineering**

- WebSocket for real-time communication
- FastAPI async capabilities
- Error handling & reconnection logic

✅ **Data Visualization**

- Streamlit dashboard development
- Real-time chart updates
- User experience design

✅ **DevOps & Containerization**

- Docker multi-stage builds
- Docker Compose orchestration
- Service dependency management

## 📈 Real-World Applications

- 🏭 **Industrial IoT:** Machine sensor monitoring & predictive maintenance
- 🏥 **Healthcare:** Patient vital signs tracking in real-time
- 🚗 **Fleet Management:** GPS tracking & vehicle diagnostics
- 🌍 **Environmental Monitoring:** Weather station networks
- 🏠 **Smart Homes:** Home automation & security systems
- ⚡ **Energy Management:** Smart grid monitoring

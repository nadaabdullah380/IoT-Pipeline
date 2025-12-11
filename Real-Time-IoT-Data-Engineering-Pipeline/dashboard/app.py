"""
    The provided Python script creates a real-time IoT monitoring dashboard using Streamlit, fetching
    data from a PostgreSQL database and displaying key performance indicators, trend charts, alert
    distribution, region activity, and raw telemetry data.
    
    :param df: The `df` parameter in the code represents a pandas DataFrame that contains sensor
    readings data from an IoT device. The data includes information such as device ID, timestamp,
    temperature, humidity, battery level, alert level, status, region, and other relevant metrics. The
    DataFrame is used to generate visualizations
"""
import streamlit as st
import pandas as pd
from sqlalchemy import create_engine
from datetime import datetime
import altair as alt
import time

# Streamlit Page Config
st.set_page_config(page_title="IoT Monitoring Dashboard", layout="wide", page_icon="📡")


# DB Connection (Docker)
db_uri = "postgresql+psycopg2://iot_user:iot_pass@postgres:5432/iot"
engine = create_engine(db_uri)

refresh_interval = 3


# KPI Cards
def kpi_cards(df):
    col1, col2, col3, col4, col5 = st.columns(5)

    total_devices = df["device_id"].nunique()
    overheat = df[df["overheat"] == True].shape[0]
    low_battery = df[df["low_battery"] == True].shape[0]
    critical = df[df["alert_level"] == "critical"].shape[0]

    active = df[df["status"] == "active"].shape[0]

    col1.metric("📟 Devices", total_devices)
    col2.metric("🔥 Overheating", overheat)
    col3.metric("🔋 Low Battery", low_battery)
    col4.metric("🚨 Critical Alerts", critical)
    col5.metric("🟢 Active", active)


# Smooth Trend Line Chart
def create_line_chart(df, value, title, y_label):
    df = df.copy()

    # Smooth with rolling average
    df["smooth"] = df.groupby("device_id")[value].transform(
        lambda x: x.rolling(5, min_periods=1).mean()
    )

    return (
        alt.Chart(df)
        .mark_line(point=False)
        .encode(
            x=alt.X("timestamp:T", title="Time"),
            y=alt.Y("smooth:Q", title=y_label),
            color="device_id:N",
            tooltip=["timestamp", "device_id", value],
        )
        .properties(title=title, height=300)
        .interactive()
    )


# Alert Distribution Charts
def alert_distribution(df):
    alert_df = df["alert_level"].value_counts().reset_index()
    alert_df.columns = ["alert_level", "count"]

    return (
        alt.Chart(alert_df)
        .mark_bar()
        .encode(
            x="alert_level:N",
            y="count:Q",
            color="alert_level:N",
            tooltip=["alert_level", "count"],
        )
        .properties(title="🚨 Alert Level Distribution", height=300)
    )


def region_distribution(df):
    region_df = df.groupby("region").size().reset_index(name="count")

    return (
        alt.Chart(region_df)
        .mark_bar()
        .encode(
            x="region:N",
            y="count:Q",
            color="region:N",
            tooltip=["region", "count"],
        )
        .properties(title="🌍 Region Activity", height=300)
    )


# MAIN LOOP
placeholder = st.empty()
timestamp_placeholder = st.empty()

while True:
    try:
        df = pd.read_sql(
            "SELECT * FROM sensor_readings ORDER BY timestamp DESC LIMIT 300", engine
        )

        if df.empty:
            st.warning("⚠️ No data yet — waiting for stream...")
            time.sleep(refresh_interval)
            continue

        df["timestamp"] = pd.to_datetime(df["timestamp"])

        # Keep only latest 25 entries per device for performance
        df = df.sort_values("timestamp").groupby("device_id").tail(25)

        with placeholder.container():

            # KPIs
            st.markdown("## 📊 Real-Time IoT Analytics")
            kpi_cards(df)
            st.markdown("---")

            # Device Filter
            device_list = sorted(df["device_id"].unique())
            selected = st.multiselect(
                "Filter Devices:",
                device_list,
                default=device_list,
                key=f"device_filter_{int(time.time())}",
            )

            df = df[df["device_id"].isin(selected)]

            # Trend Tabs
            st.markdown("### 📈 Sensor Trends")

            tab1, tab2, tab3 = st.tabs(["🌡 Temperature", "💧 Humidity", "🔋 Battery"])

            with tab1:
                temp_chart = create_line_chart(
                    df, "temperature", "Temperature Trends", "°C"
                )
                st.altair_chart(temp_chart, width="stretch")

            with tab2:
                humidity_chart = create_line_chart(
                    df, "humidity", "Humidity Trends", "%"
                )
                st.altair_chart(humidity_chart, width="stretch")

            with tab3:
                battery_chart = create_line_chart(df, "battery", "Battery Levels", "%")
                st.altair_chart(battery_chart, width="stretch")

            st.markdown("---")

            # Alert analytics
            st.markdown("### 🚨 Alerts & Regions")

            c1, c2 = st.columns(2)

            with c1:
                st.altair_chart(alert_distribution(df), width="stretch")
            with c2:
                st.altair_chart(region_distribution(df), width="stretch")

            st.markdown("---")

            # Raw Table + Download
            with st.expander("🗂 Raw Telemetry Data"):
                st.dataframe(df.sort_values("timestamp", ascending=False), height=400)

                st.download_button(
                    label="⬇ Download CSV",
                    data=df.to_csv(index=False),
                    file_name="telemetry_data.csv",
                    mime="text/csv",
                    key=f"download_{int(time.time())}",
                )

        timestamp_placeholder.caption(
            f"⏱ Last Updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        )

    except Exception as e:
        st.error(f"❌ Dashboard Error: {e}")

    time.sleep(refresh_interval)

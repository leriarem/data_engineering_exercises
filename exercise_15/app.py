import streamlit as st
import pandas as pd

# Set the dashboard title
st.title("Stock Price Monitoring")

# Read data from the local CSV file
df = pd.read_csv("stock_prices.csv")

# Convert timestamps to datetime format
df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)

# Sort data chronologically
df = df.sort_values("timestamp")

# Display the latest stock price
st.metric("Latest TSLA Price", f"${df['price'].iloc[-1]:.2f}")

# Visualize stock price changes
st.line_chart(
    df,
    x="timestamp",
    y="price"
)

# Display collected data
st.subheader("Collected Stock Prices")
st.dataframe(df)

# Visualize stock price changes
st.line_chart(
    df,
    x="timestamp",
    y="price",
    point=True
)

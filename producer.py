import yfinance as yf
import time
import json
from kafka import KafkaProducer

# Connect to Kafka
producer = KafkaProducer(
    bootstrap_servers="127.0.0.1:9092",
    value_serializer=lambda v: json.dumps(v).encode("utf-8")
)

# Define the stock ticker
symbol = "TSLA"
stock = yf.Ticker(symbol)

# Initialize the previous price
previous_price = None

# Continuously check the stock price
while True:

    # Retrieve the latest available stock data
    data = stock.history(period="5d", interval="1m")

    if not data.empty:

        price = round(float(data["Close"].iloc[-1]), 2)

        # Check whether the price has changed
        if price != previous_price:

            # Create a message
            message = {
                "symbol": symbol,
                "price": price,
                "timestamp": data.index[-1].isoformat()
            }

            # Send the message to Kafka
            producer.send("stock_prices", value=message).get(timeout=10)

            print(f"Sent to Kafka: {message}")

            # Update the previous price
            previous_price = price

        else:
            print("Price has not changed")

    else:
        print("No data available")

    # Wait before the next request
    time.sleep(60)
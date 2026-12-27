import json
import csv
import os
from kafka import KafkaConsumer

# Connect to Kafka and subscribe to the topic
consumer = KafkaConsumer(
    "stock_prices",
    bootstrap_servers="127.0.0.1:9092",
    auto_offset_reset="earliest",
    group_id="stock_price_consumer",
    value_deserializer=lambda v: json.loads(v.decode("utf-8"))
)

# Define the output file
file_name = "stock_prices.csv"

# Check whether the file already exists
file_exists = os.path.exists(file_name)

# Open the CSV file in append mode
with open(file_name, "a", newline="", encoding="utf-8") as file:

    writer = csv.DictWriter(
        file,
        fieldnames=["symbol", "price", "timestamp"]
    )

    # Write column names if the file is new
    if not file_exists:
        writer.writeheader()

    print("Listening for Kafka messages...")

    # Read incoming messages
    for message in consumer:

        data = message.value

        # Save data to the CSV file
        writer.writerow(data)
        file.flush()

        print(f"Saved to CSV: {data}")

# Estimate data storage costs over five years in BigQuery for a company that collects 5 Gb of data every day and keeps all the old data. 
import pandas as pd
import matplotlib.pyplot as plt

# Input parameters
daily_data_gb = 5
# Convert gigabytes (GB) to gibibytes (GiB)
# because BigQuery storage pricing is based on GiB
daily_data_gib = daily_data_gb * 10**9 / 1024**3

years = 5
days_per_year = 365
hours_per_day = 24

# BigQuery logical storage pricing (us-central1)
active_price = 0.000031507
long_term_price = 0.000021918

free_storage = 10 #GiB each month
long_term_threshold = 90 #days

results = []

# Calculate annual storage costs
for year in range(1, years + 1):

    annual_cost = 0

    for day in range(
        (year - 1) * days_per_year + 1,
        year * days_per_year + 1
    ):

        # Calculate active and long-term storage
        active_storage = min(day, long_term_threshold) * daily_data_gib

        long_term_storage = max(day - long_term_threshold, 0) * daily_data_gib

        # Apply the free storage allowance to active storage
        billable_active_storage = max(active_storage - free_storage, 0)

        # Calculate daily storage costs
        daily_cost = (
            billable_active_storage * active_price
            + long_term_storage * long_term_price
        ) * hours_per_day

        annual_cost += daily_cost

    results.append({
        "Year": year,
        "Total storage GB": year * days_per_year * daily_data_gb,
        "Total storage GiB": year * days_per_year * daily_data_gib,
        "Annual cost USD": annual_cost
    })

# Create a DataFrame
df = pd.DataFrame(results)

# Calculate cumulative costs
df["Cumulative cost USD"] = df["Annual cost USD"].cumsum()

# Display results
print(df.round(2))

print(
    f"\nTotal five-year storage cost: "
    f"${df['Annual cost USD'].sum():,.2f}"
)

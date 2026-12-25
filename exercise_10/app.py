
# ==================================================
# IMPORT LIBRARIES
# ==================================================

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import json
from pathlib import Path
import folium
from streamlit_folium import st_folium


# ==================================================
# APPLICATION CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Polar Exercise Dashboard",
    layout="wide"
)

st.title("Polar Exercise Dashboard")

st.write("Analysis of Polar sportswatch training data.")


# ==================================================
# PART B. GENERAL EXERCISE DASHBOARD
# ==================================================

def show_overview():

    # Load exercise data from the CSV file
    df = pd.read_csv(
        "exercises_summary.csv",
        parse_dates=["start_time", "stop_time"]
    )

    # Determine the available date range
    min_date = df["start_time"].min().date()
    max_date = df["start_time"].max().date()

    # Create a date range filter
    selected_dates = st.date_input(
        "Select training period",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date
    )

    # Filter exercises by the selected date range
    if len(selected_dates) == 2:

        start_date, end_date = selected_dates

        df = df[
            (df["start_time"].dt.date >= start_date) &
            (df["start_time"].dt.date <= end_date)
        ].copy()

    # Handle empty filter results
    if df.empty:
        st.warning("No exercises found for the selected period.")
        return

    # Display key training metrics
    st.subheader("Training Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total exercises",
        len(df)
    )

    col2.metric(
        "Average distance",
        f"{df['distance_km'].mean():.2f} km"
    )

    col3.metric(
        "Average duration",
        f"{df['duration_minutes'].mean():.2f} min"
    )

    col4.metric(
        "Average heart rate",
        f"{df['avg_heart_rate'].mean():.0f} bpm"
    )

    # Display the exercise data
    st.subheader("Exercise Data")
    st.dataframe(df)

    # Visualize exercise distance over time
    st.subheader("Distance Over Time")

    st.line_chart(
        df,
        x="start_time",
        y="distance_km",
        x_label="Training date",
        y_label="Distance (km)"
    )

    # Extract the year and month
    df["month"] = df["start_time"].dt.strftime("%Y-%m")

    # Calculate total distance per month
    monthly_distance = (
        df.groupby("month")["distance_km"]
        .sum()
        .reset_index()
    )

    # Visualize total monthly distance
    st.subheader("Total Monthly Distance")

    st.bar_chart(
        monthly_distance,
        x="month",
        y="distance_km",
        x_label="Month",
        y_label="Total distance (km)"
    )

    # Visualize the distribution of average heart rate
    st.subheader("Average Heart Rate Distribution")

    # Create a figure and axes
    fig, ax = plt.subplots(figsize=(8, 4))

    # Create a histogram
    ax.hist(
        df["avg_heart_rate"],
        bins=10,
        edgecolor="black"
    )

    # Set axis labels
    ax.set_xlabel("Average heart rate (bpm)")
    ax.set_ylabel("Number of exercises")

    # Display the figure
    st.pyplot(fig)

    # Release the figure resources
    plt.close(fig)


# ==================================================
# PART C. INDIVIDUAL EXERCISE ANALYSIS
# ==================================================

def show_individual_exercise():

    st.header("Individual Exercise Analysis")

    # Find all original JSON files
    data_dir = Path("Polar_for_Exercise")
    json_files = sorted(data_dir.rglob("*.json"))

    # Check whether JSON files are available
    if not json_files:
        st.warning("No JSON files found.")
        return

    # Create an exercise selection menu
    selected_file = st.selectbox(
        "Select a training session",
        options=json_files,
        format_func=lambda file: file.name[17:27]
    )

    # Load the selected JSON file
    with open(selected_file, "r", encoding="utf-8") as file:
        data = json.load(file)

    # Extract the exercise and detailed measurements
    exercise = data["exercises"][0]
    samples = exercise["samples"]


    # --------------------------------------------------
    # HEART RATE ANALYSIS
    # --------------------------------------------------

    st.subheader("Heart Rate Analysis")

    # Extract heart rate measurements
    hr_samples = samples["heartRate"]

    # Convert measurements to a DataFrame
    df_hr = pd.DataFrame(hr_samples)

    # Convert timestamps to datetime format
    df_hr["dateTime"] = pd.to_datetime(df_hr["dateTime"])

    # Convert heart rate values to numeric format
    df_hr["value"] = pd.to_numeric(
        df_hr["value"],
        errors="coerce"
    )

    # Count missing measurements
    st.caption(
        f"Missing measurements: {df_hr['value'].isna().sum()}"
    )

    # Visualize heart rate over time
    st.line_chart(
        df_hr,
        x="dateTime",
        y="value",
        x_label="Time",
        y_label="Heart rate (bpm)"
    )


    # --------------------------------------------------
    # SPEED ANALYSIS
    # --------------------------------------------------

    st.subheader("Speed Analysis")

    # Extract speed measurements
    speed_samples = samples["speed"]

    # Convert measurements to a DataFrame
    df_speed = pd.DataFrame(speed_samples)

    # Convert timestamps to datetime format
    df_speed["dateTime"] = pd.to_datetime(
        df_speed["dateTime"]
    )

    # Convert speed values to numeric format
    df_speed["value"] = pd.to_numeric(
        df_speed["value"],
        errors="coerce"
    )

    # Count missing measurements
    st.caption(
        f"Missing measurements: {df_speed['value'].isna().sum()}"
    )

    # Visualize speed over time
    st.line_chart(
        df_speed,
        x="dateTime",
        y="value",
        x_label="Time",
        y_label="Speed"
    )


    # --------------------------------------------------
    # ALTITUDE ANALYSIS
    # --------------------------------------------------

    st.subheader("Altitude Analysis")

    # Extract altitude measurements
    altitude_samples = samples["altitude"]

    # Convert measurements to a DataFrame
    df_altitude = pd.DataFrame(altitude_samples)

    # Convert timestamps to datetime format
    df_altitude["dateTime"] = pd.to_datetime(
        df_altitude["dateTime"]
    )

    # Convert altitude values to numeric format
    df_altitude["value"] = pd.to_numeric(
        df_altitude["value"],
        errors="coerce"
    )

    # Visualize altitude over time
    st.line_chart(
        df_altitude,
        x="dateTime",
        y="value",
        x_label="Time",
        y_label="Altitude"
    )


    # --------------------------------------------------
    # GPS ROUTE ANALYSIS
    # --------------------------------------------------

    st.subheader("GPS Route Analysis")

    # Extract GPS route measurements
    route_samples = samples.get("recordedRoute", [])

    # Convert GPS measurements to a DataFrame
    df_route = pd.DataFrame(route_samples)

    # Check whether GPS coordinates are available
    if {"latitude", "longitude"}.issubset(df_route.columns):

        # Remove missing GPS coordinates
        df_route = df_route.dropna(
            subset=["latitude", "longitude"]
        )

        # Extract GPS coordinates
        coordinates = df_route[
            ["latitude", "longitude"]
        ].values.tolist()

        if len(coordinates) >= 2:

            # Calculate the map center
            lat_mean = df_route["latitude"].mean()
            long_mean = df_route["longitude"].mean()

            # Create an interactive map
            my_map = folium.Map(
                location=[lat_mean, long_mean],
                zoom_start=14
            )

            # Draw the exercise route
            folium.PolyLine(
                coordinates,
                color="blue",
                opacity=1
            ).add_to(my_map)

            # Add the start marker
            folium.Marker(
                location=coordinates[0],
                popup="Start",
                icon=folium.Icon(color="green")
            ).add_to(my_map)

            # Add the finish marker
            folium.Marker(
                location=coordinates[-1],
                popup="Finish",
                icon=folium.Icon(color="red")
            ).add_to(my_map)

            # Adjust the map to the entire route
            my_map.fit_bounds(coordinates)

            # Display the interactive map
            st_folium(
                my_map,
                width=700,
                height=500
            )

        else:
            st.warning(
                "Not enough GPS points to display a route."
            )

    else:
        st.warning(
            "No GPS data available for this exercise."
        )


# ==================================================
# APPLICATION TABS
# ==================================================

tab1, tab2 = st.tabs([
    "Training Overview",
    "Individual Exercise"
])

# Display Part B
with tab1:
    show_overview()

# Display Part C
with tab2:
    show_individual_exercise()

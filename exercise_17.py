from datetime import datetime
from airflow.sdk import dag, task
from google.cloud import bigquery
import pandas as pd

# Google Cloud configuration
PROJECT_ID = "exercise-6-09112026"
DATASET_ID = "exercise_17"

# BigQuery source and destination tables
SOURCE_TABLE = "bigquery-public-data.usa_names.usa_1910_current"
PYTHON_TABLE = f"{PROJECT_ID}.{DATASET_ID}.names_python"
SQL_TABLE = f"{PROJECT_ID}.{DATASET_ID}.names_sql"

# Define the Airflow DAG
@dag(
    dag_id="exercise_17_bigquery_pipeline",
    start_date=datetime(2026, 12, 27),
    schedule=None,
    catchup=False,
    tags=["exercise_17", "bigquery", "etl"]
)
def bigquery_pipeline():

    # Task 1: Extract data from BigQuery
    @task
    def extract_data():
        client = bigquery.Client(project=PROJECT_ID)

        query = f"""
            SELECT
                year,
                gender,
                name,
                SUM(number) AS total_births
            FROM `{SOURCE_TABLE}`
            WHERE year BETWEEN 2010 AND 2020
            GROUP BY year, gender, name
            QUALIFY ROW_NUMBER() OVER (
                PARTITION BY year, gender
                ORDER BY SUM(number) DESC, name
            ) <= 10
        """

        df = client.query(query).to_dataframe(
            create_bqstorage_client=False
        )

        return df.to_dict(orient="records")

    # Task 2: Transform data using Python
    @task
    def transform_data(records):
        df = pd.DataFrame(records)

        # Sort names by popularity
        df = df.sort_values(
            ["year", "gender", "total_births", "name"],
            ascending=[True, True, False, True]
        )

        # Calculate popularity rank
        df["rank"] = (
            df.groupby(["year", "gender"]).cumcount() + 1
        )

        # Calculate percentage within each group
        df["percentage"] = (
            df["total_births"]
            / df.groupby(["year", "gender"])["total_births"]
                .transform("sum")
            * 100
        ).round(2)

        return df.to_dict(orient="records")

    # Task 3: Load transformed data into BigQuery
    @task
    def load_data(records):
        client = bigquery.Client(project=PROJECT_ID)

        df = pd.DataFrame(records)

        # Configure the BigQuery load job
        job_config = bigquery.LoadJobConfig(
            write_disposition="WRITE_TRUNCATE"
        )

        # Upload the DataFrame to BigQuery
        job = client.load_table_from_dataframe(
            df,
            PYTHON_TABLE,
            job_config=job_config
        )

        # Wait for the load job to complete
        job.result()

        print(f"Loaded {len(df)} rows into {PYTHON_TABLE}")

    # Task 4: Transform data directly in BigQuery
    @task
    def sql_action_query():
        client = bigquery.Client(project=PROJECT_ID)

        query = f"""
            CREATE OR REPLACE TABLE `{SQL_TABLE}` AS
            SELECT
                name,
                gender,
                COUNT(DISTINCT year) AS years_in_top10,
                SUM(total_births) AS total_births,
                ROUND(AVG(total_births), 2) AS avg_annual_births
            FROM `{PYTHON_TABLE}`
            GROUP BY name, gender
        """

        client.query(query).result()

        print(f"SQL transformation completed: {SQL_TABLE}")

    # Define task dependencies
    extracted = extract_data()
    transformed = transform_data(extracted)
    loaded = load_data(transformed)

    loaded >> sql_action_query()


# Instantiate the DAG
bigquery_pipeline()

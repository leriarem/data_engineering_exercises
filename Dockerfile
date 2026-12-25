# Use Python as the base image
FROM python:3.12-slim

# Set the working directory inside the container
WORKDIR /app

# Copy the requirements file into the image
COPY requirements.txt .

# Install the required Python libraries
RUN pip install --no-cache-dir -r requirements.txt

# Copy the Streamlit application into the image
COPY streamlit_population.py .

# Copy the population dataset into the image
COPY population_country_columns.csv .

# Document the port used by Streamlit
EXPOSE 8501

# Start the Streamlit application
CMD ["streamlit", "run", "streamlit_population.py", "--server.address=0.0.0.0", "--server.port=8501"]
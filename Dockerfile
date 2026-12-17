
FROM python:3.14-slim

WORKDIR /app

# Copy Python application
COPY practise.py .

# Create directory for persistent inventory data
RUN mkdir -p /app/data

# Copy input CSV files
COPY stock_details.csv transactions.csv /app/data/

# Configure environment variables
ENV DATA_DIR=/app/data
ENV TRANSACTIONS_FILE=/app/data/transactions.csv
ENV STOCK_FILE=/app/data/stock_details.csv

# Run inventory monitoring application
CMD ["python", "practise.py"]

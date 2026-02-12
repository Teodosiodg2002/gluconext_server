import os
import psycopg2
from datetime import datetime

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "database": os.getenv("DB_NAME", "carp_predictions"),
    "user": os.getenv("DB_USER", "admin"),
    "password": os.getenv("DB_PASSWORD", "admin")
}

def fetch_glucose_data(user_id=None, start_date=None, end_date=None):
    conn = psycopg2.connect(**DB_CONFIG)
    cursor = conn.cursor()
    query = "SELECT patient_id, glucose_value, timestamp FROM processed_glucose WHERE 1=1"
    params = []
    if user_id:
        query += " AND patient_id = %s"
        params.append(user_id)
    if start_date:
        query += " AND timestamp >= %s"
        params.append(start_date)
    if end_date:
        query += " AND timestamp <= %s"
        params.append(end_date)
    cursor.execute(query, tuple(params))
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return [
        {
            "patient_id": row[0],
            "glucose_value": row[1],
            "timestamp": row[2].isoformat() if isinstance(row[2], datetime) else row[2]
        }
        for row in rows
    ]

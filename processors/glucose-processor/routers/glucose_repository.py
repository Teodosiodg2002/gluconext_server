import os
import psycopg2
from typing import List
from domain.glucose import GlucoseCriteria, GlucoseRecord

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "database": os.getenv("DB_NAME", "processors"),
    "user": os.getenv("DB_USER", "admin"),
    "password": os.getenv("DB_PASSWORD", "admin")
}

class GlucoseRepository:
    def fetch(self, criteria: GlucoseCriteria) -> List[GlucoseRecord]:
        print(criteria)
        print(criteria.user_id)
        print(criteria.study_id)
        print(criteria.start_date)
        print(criteria.end_date)
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()
        query = "SELECT patient_id, study_id, glucose_value, timestamp, received_at FROM processed_glucose WHERE 1=1"
        params = []
        if criteria.user_id:
            query += " AND patient_id = %s"
            params.append(criteria.user_id)
        if criteria.study_id:
            query += " AND study_id = %s"
            params.append(criteria.study_id)
        if criteria.start_date:
            query += " AND timestamp >= %s"
            params.append(criteria.start_date)
        if criteria.end_date:
            query += " AND timestamp <= %s"
            params.append(criteria.end_date)
        cursor.execute(query, tuple(params))
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        return [GlucoseRecord(row[0], row[1], row[2], row[3]) for row in rows]

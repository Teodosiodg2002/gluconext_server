from typing import Optional
from datetime import datetime

class Criteria:
    def __init__(self, user_id: Optional[str] = None, study_id: Optional[str] = None, start_date: Optional[datetime] = None, end_date: Optional[datetime] = None):
        self.user_id = user_id
        self.study_id = study_id
        self.start_date = start_date
        self.end_date = end_date

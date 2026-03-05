"""
Shared utilities for CARP data processors
"""
import logging
from typing import Optional

logger = logging.getLogger(__name__)


class DatabaseConnection:
    """Utility class for database connections"""
    
    def __init__(self, host: str, name: str, user: str, password: str):
        self.host = host
        self.name = name
        self.user = user
        self.password = password
    
    def connect(self):
        """Establish database connection"""
        logger.info(f"Connecting to {self.name} at {self.host}...")
        # Connection logic here
        pass


class RabbitMQConnection:
    """Utility class for RabbitMQ connections"""
    
    def __init__(self, host: str, user: str, password: str):
        self.host = host
        self.user = user
        self.password = password
    
    def connect(self):
        """Establish RabbitMQ connection"""
        logger.info(f"Connecting to RabbitMQ at {self.host}...")
        # Connection logic here
        pass


class DataProcessor:
    """Base class for data processors"""
    
    def __init__(self, name: str):
        self.name = name
        self.logger = logging.getLogger(self.__class__.__name__)
    
    def process(self, data: dict) -> dict:
        """Process data - override in subclasses"""
        raise NotImplementedError("Subclasses must implement process()")

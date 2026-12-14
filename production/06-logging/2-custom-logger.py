from datetime import datetime,timezone
from logging.handlers import RotatingFileHandler
import logging 
import json

class JSONFormatter(logging.Formatter):
    def format(self,record):
        log_data ={
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }

        # Add extra fields if they exist
        if hasattr(record, 'user_id'):
            log_data["user_id"] = record.user_id

        if hasattr(record, 'model'):
            log_data["model"] = record.model

        if hasattr(record, 'latency_ms'):
            log_data["latency_ms"] = record.latency_ms

        if hasattr(record, 'tokens_used'):
            log_data["tokens_used"] = record.tokens_used

        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)

        return json.dumps(log_data)
    

logger = logging.getLogger("db")

logger.setLevel(logging.DEBUG)

logger.propagate = False

console_handler = logging.StreamHandler()
file_handler = RotatingFileHandler(filename="app.log",mode="a",maxBytes=5*1024*1024,backupCount=3)

formatter = JSONFormatter()

console_handler.setFormatter(formatter)
file_handler.setFormatter(formatter)

logger.addHandler(console_handler)
logger.addHandler(file_handler)

logger.info("AI App started")
logger.error("Failed to process request",extra={"user_id": 2212, "model": "gpt-6-luna", "latency_ms": 22, "tokens_used": 1222})


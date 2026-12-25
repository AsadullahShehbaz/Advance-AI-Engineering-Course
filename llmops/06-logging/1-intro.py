import logging
from logging.handlers import RotatingFileHandler
logging.basicConfig(level=logging.DEBUG, format="%(asctime)s | %(levelname)s |  %(message)s")

logger = logging.getLogger("db")

logger.setLevel(logging.DEBUG)

logger.propagate = False

console_handler = logging.StreamHandler()
file_handler = RotatingFileHandler(filename="app.log",mode="a",maxBytes=5*1024*1024,backupCount=3)

formatter = logging.Formatter("%(asctime)s | %(name)s | %(levelname)s |  %(message)s")

console_handler.setFormatter(formatter)
file_handler.setFormatter(formatter)

logger.addHandler(console_handler)
logger.addHandler(file_handler)

logger.info("AI App started")
logger.error("Failed to process request")

user_id = 2212
model="gpt-6-luna"
latency_ms = 22
tokens_used = 1222

# logger.info(f"User {user_id} used model {model} with latency {latency_ms} ms and tokens used {tokens_used}")

logger.info("User %d used model %s with latency %d ms and tokens used %d", user_id, model, latency_ms, tokens_used)

def divide(a, b):
    try:
        return a / b
    except ZeroDivisionError as e:
        logger.exception("Exception occurred while dividing %d by %d", a, b)
        raise 


# divide(22,0)

logger.error("LLM model failed to respond in time")
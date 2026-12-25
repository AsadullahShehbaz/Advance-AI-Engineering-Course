import os

import redis
from dotenv import load_dotenv


# Load environment variables
load_dotenv()

# Get Redis connection URL
redis_url = os.getenv("REDIS_URL")

if not redis_url:
    raise ValueError("REDIS_URL is missing!")

# Create Redis client
client = redis.Redis.from_url(
    redis_url , decode_responses=True
)

# Test connection
try:
    client.ping()
    print("Connected to Redis Cloud!")

    # Store a value
    client.set("message", "Asadullah AI!")

    # Retrieve the value
    response = client.get("message")
    print("Redis response:", response)
except Exception as e:
    print(e)
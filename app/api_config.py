import os

from dotenv import load_dotenv


load_dotenv()


BACKEND_API_KEY = os.getenv(
    "BACKEND_API_KEY", ""
).strip()


ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        "ALLOWED_ORIGINS",
        "http://localhost:5173,"
        "http://127.0.0.1:5173"
    ).split(",")
    if origin.strip()
]
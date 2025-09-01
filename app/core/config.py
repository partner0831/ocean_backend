import os
from dotenv import load_dotenv

load_dotenv()  # Carga variables desde .env

class Settings:
    MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
    ALLOWED_ORIGINS = [
        "http://localhost:3000",
        "http://45.88.188.234:3000",
    ]

settings = Settings()

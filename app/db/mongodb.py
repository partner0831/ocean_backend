from motor.motor_asyncio import AsyncIOMotorClient
from app.core.config import settings

client = AsyncIOMotorClient(settings.MONGO_URI)
db = client["voting_db"]
votes_collection = db["votes"]
coldkeys_user_collection = db["coldkeys_user"]  # New collection
subnet_collection = db["subnets"]
total_liquidity_collection = db["liquities"]

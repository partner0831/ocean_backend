from pydantic import BaseModel, Field
from typing import List, Optional, Literal
from datetime import datetime

class Weight(BaseModel):
    id: int
    weight: float

class VoteCreateRequest(BaseModel):
    coldkey: str
    weights: List[Weight]
    message: str
    signature: str
    stake: Optional[float] = None
    liquidity: Optional[float] = None
    apy: Optional[float] = None

class VoteResponse(BaseModel):
    id: str = Field(..., alias="_id")
    date: datetime
    coldkey: str
    role: Literal["miner", "holder"]
    weights: List[Weight]
    liquidity: Optional[float]
    stake: Optional[float]
    apy: Optional[float]

class VerifyRequest(BaseModel):
    message: str
    coldkey: str
    signature: str

class VerifyResponse(BaseModel):
    verified: bool
    coldkey: str
    message: str = None

class SubnetModel(BaseModel):
    netuid: int
    user_liquidity_enabled: bool
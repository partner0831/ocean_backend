from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.endpoints import votes, summary, coldkey, subnet
from app.core.config import settings

app = FastAPI()

# CORS config
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Rutas
app.include_router(votes.router, prefix="/vote", tags=["Vote"])
app.include_router(votes.votes_list_router, tags=["Vote"])
app.include_router(votes.subnet_router, prefix="/subnet", tags=["Subnet"])
app.include_router(summary.router, prefix="/summary", tags=["Summary"])
app.include_router(coldkey.router, prefix="/coldkey", tags=["Coldkey"])
app.include_router(subnet.router, prefix="/net", tags=["NetInfo"])
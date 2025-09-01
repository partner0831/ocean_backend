from fastapi import APIRouter, HTTPException
from app.db.mongodb import votes_collection
from app.db.mock_data import MOCK_MINERS

router = APIRouter()

def get_miner_info(coldkey: str):
    for miner in MOCK_MINERS:
        if miner["coldkey"] == coldkey:
            return miner
    return None

@router.get("/{coldkey}")
async def get_coldkey_detail(coldkey: str):
    miner_info = get_miner_info(coldkey)
    role = "miner" if miner_info else "holder"

    vote_doc = await votes_collection.find_one({"coldkey": coldkey})
    if not vote_doc:
        raise HTTPException(status_code=404, detail="Vote not found for this coldkey.")
    vote_doc["_id"] = str(vote_doc["_id"])

    return {
        "coldkey": coldkey,
        "role": role,
        "vote": vote_doc,
        "miner_info": miner_info,
    }
